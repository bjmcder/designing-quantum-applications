"""Execution: run the variational loop for every (mapping, ansatz) pair.

The variational loop (VQE):

    1. A classical optimizer (COBYLA) proposes the ansatz angles theta.
    2. The Estimator runs the circuit and returns the energy <H>.
    3. The optimizer lowers <H> and goes back to step 1.

The loop is restarted from a few random points because the landscape has local
minima. Every pair of fermion mapping and ansatz gets the same budget and the
same random numbers, so the differences in the results come from the pair, not
from luck. The Hamiltonian includes the number penalty for every ansatz; it
costs nothing for those that conserve the numbers of nucleons.

Called from main.py. With no backend name it runs on the Aer simulator, where
the energy is exact unless ``shots`` is set. With a backend name it runs on
IBM hardware inside a single Session, with the default saved IBM account.

Seeds: main.py passes one seed (SEED = 1 by default). The Aer Estimator takes
one child seed per energy from a generator made from it, so a rerun prints
the same numbers. Each pair also starts its own generator from the seed for
its starting angles and its transpiler seed, so every pair gets the same
starting angles. A hardware run is never reproducible by seed.
"""

import time

import numpy as np
from encoding import ANSATZES, build_ansatz, circuit_cost, initial_point
from ops import MAPPINGS, PENALTY, build_hamiltonian, exact_energies, nucleus_name
from qiskit.primitives import PrimitiveResult
from qiskit.primitives.containers.estimator_pub import EstimatorPub
from qiskit.primitives.primitive_job import PrimitiveJob
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2 as AerEstimator
from scipy.optimize import minimize


def child_seed(rng: np.random.Generator) -> int:
    """Draw one seed for one simulator call from the run's generator."""
    return int(rng.integers(2**31 - 1))


class SeededEstimator(AerEstimator):
    """Aer EstimatorV2 that gives every PUB its own seed from ``rng``.

    With one fixed seed, Aer would add the same noise to every expectation
    value. A new seed per PUB, drawn in program order, keeps the noise
    independent from one PUB to the next and still makes a rerun print the
    same numbers.
    """

    def __init__(self, rng: np.random.Generator, *, options=None):
        super().__init__(options=options)
        self._rng = rng

    def run(self, pubs, *, precision=None):
        if precision is None:
            precision = self.options.default_precision
        coerced = [EstimatorPub.coerce(pub, precision) for pub in pubs]
        self._validate_pubs(coerced)
        seeds = [child_seed(self._rng) for _ in coerced]
        job = PrimitiveJob(self._run_seeded, coerced, seeds)
        job._submit()
        return job

    def _run_seeded(self, pubs, seeds):
        results = []
        for pub, seed in zip(pubs, seeds):
            options = {
                "default_precision": self.options.default_precision,
                "backend_options": dict(self.options.backend_options),
                "run_options": {
                    **self.options.run_options,
                    "seed_simulator": seed,
                },
            }
            results.append(AerEstimator(options=options)._run_pub(pub))
        return PrimitiveResult(results, metadata={"version": 2})


def get_primitives(backend_name: str | None, rng: np.random.Generator):
    """Create the backend, the Estimator and, on hardware, a Session.

    Args:
        backend_name: IBM backend name, or None for the Aer simulator.
        rng: The run's generator. The Aer Estimator draws one seed per
            energy from it. Hardware ignores it.

    Returns:
        (backend, estimator, session). The session is None on the simulator.
    """
    if backend_name is None:
        return AerSimulator(), SeededEstimator(rng), None
    # Only hardware runs need qiskit_ibm_runtime and a saved IBM account.
    # QiskitRuntimeService() with no arguments uses the default saved account.
    from qiskit_ibm_runtime import EstimatorV2, QiskitRuntimeService, Session

    backend = QiskitRuntimeService().backend(backend_name)
    # A Session keeps our place at the front of the queue for the whole loop.
    session = Session(backend=backend)
    return backend, EstimatorV2(mode=session), session


def minimize_energy(estimator, circuit, hamiltonian, x0, precision, maxiter):
    """Minimize <H>(theta) with COBYLA.

    An ansatz without angles, such as the reference state, is evaluated once.

    Args:
        estimator: Estimator primitive that returns <H>.
        circuit: Transpiled ansatz.
        hamiltonian: Hamiltonian on the same qubit layout as ``circuit``.
        x0: Starting angles in radians.
        precision: Target standard error of each energy, 0 for exact energies.
        maxiter: Maximum optimizer iterations.

    Returns:
        (best angles, list of every energy evaluated).
    """
    history = []

    def energy(theta):
        """Energy at the angles ``theta``, recorded in ``history``."""
        job = estimator.run([(circuit, hamiltonian, theta, precision)])
        history.append(float(job.result()[0].data.evs))
        return history[-1]

    if len(x0) == 0:
        energy(x0)
        return x0, history
    result = minimize(energy, x0, method="COBYLA", options={"maxiter": maxiter}, tol=1e-6)
    return result.x, history


def optimize(
    z: int,
    n: int,
    n_orb: int,
    mapping: str,
    ansatz_name: str,
    estimator,
    backend,
    reps: int = 2,
    starts: int = 3,
    shots: int = 0,
    maxiter: int = 500,
    *,
    seed: int,
) -> dict:
    """Run the loop for one (mapping, ansatz) pair.

    Args:
        z: Number of protons.
        n: Number of neutrons.
        n_orb: Oscillator states per kind of nucleon.
        mapping: Fermion-to-qubit mapping, one of ``ops.MAPPINGS``.
        ansatz_name: Ansatz, one of ``encoding.ANSATZES``.
        estimator: Estimator primitive from ``get_primitives``.
        backend: Backend to transpile the circuits for.
        reps: Layers of the hardware-efficient ansatz.
        starts: Random restarts of the optimizer.
        shots: Shots per energy. 0 gives exact energies on the simulator;
            otherwise ``precision`` is 1 / sqrt(shots) MeV. On Aer this is the size
            of Gaussian noise added to each energy, whatever the scale of H.
            On hardware Runtime turns it into shots, and the real error of
            the energy is larger, because H has coefficients of several MeV.
        maxiter: Maximum optimizer iterations per restart.
        seed: Seed of the starting angles and the transpiler. Each call
            starts a new generator from it, so every pair gets the same
            starting angles.

    Returns:
        The run record: problem size, circuit cost, energy history of every
        restart, best energy in MeV, and best angles.
    """
    hamiltonian = build_hamiltonian(n_orb, mapping, z, n, PENALTY)
    ansatz = build_ansatz(ansatz_name, z, n, n_orb, mapping, reps)
    depth, two_qubit = circuit_cost(ansatz)

    # The same seed gives every pair the same starting angles.
    rng = np.random.default_rng(seed)
    n_starts = starts if ansatz.num_parameters else 1
    x0s = [
        initial_point(ansatz_name, ansatz.num_parameters, rng)
        for _ in range(n_starts)
    ]
    # Transpile once for the backend. The angles stay symbolic, so this
    # serves every step of the loop. The Hamiltonian follows the layout.
    # Aer accepts many two-qubit gates, and the transpiler breaks ties
    # between them differently from one process to the next, even with a
    # seed. The simulator therefore gets the fixed gate set of circuit_cost,
    # so a rerun with the same seed prints the same numbers.
    seed_transpiler = child_seed(rng)
    if isinstance(backend, AerSimulator):
        pm = generate_preset_pass_manager(
            basis_gates=["rz", "sx", "x", "cx"],
            optimization_level=3,
            seed_transpiler=seed_transpiler,
        )
    else:
        pm = generate_preset_pass_manager(
            backend=backend, optimization_level=3, seed_transpiler=seed_transpiler
        )
    isa = pm.run(ansatz)
    isa_h = hamiltonian.apply_layout(isa.layout)
    precision = 1 / np.sqrt(shots) if shots else 0.0

    history, best_x, best_e = [], None, np.inf
    for x0 in x0s:
        x, hist = minimize_energy(estimator, isa, isa_h, x0, precision, maxiter)
        history.append(hist)
        if min(hist) < best_e:
            best_x, best_e = x, min(hist)
    return {
        "mapping": mapping,
        "ansatz": ansatz_name,
        "qubits": hamiltonian.num_qubits,
        "terms": len(hamiltonian),
        "params": ansatz.num_parameters,
        "depth": depth,
        "two_qubit": two_qubit,
        "history": history,
        "energy": best_e,
        "theta": [float(v) for v in best_x],
    }


def run(
    z: int,
    n: int,
    n_orb: int = 2,
    mappings=MAPPINGS,
    ansatzes=ANSATZES,
    backend_name=None,
    reps: int = 2,
    starts: int = 3,
    shots: int = 0,
    maxiter: int = 500,
    *,
    seed: int,
) -> dict:
    """Optimize every (mapping, ansatz) pair for one nucleus.

    Args:
        z: Number of protons.
        n: Number of neutrons.
        n_orb: Oscillator states per kind of nucleon.
        mappings: Fermion-to-qubit mappings to try.
        ansatzes: Ansatzes to try.
        backend_name: IBM backend name, or None for the Aer simulator.
        reps: Layers of the hardware-efficient ansatz.
        starts: Random restarts of the optimizer.
        shots: Shots per energy, 0 for exact energies on the simulator.
        maxiter: Maximum optimizer iterations per restart.
        seed: Seed of the run: the Aer Estimator noise and, for every
            pair, the starting angles.

    Returns:
        The settings, the exact energies, the run time, and one run record per
        pair, as ``analysis.analyze`` expects.
    """
    rng = np.random.default_rng(seed)
    backend, estimator, session = get_primitives(backend_name, rng)
    exact = exact_energies(n_orb, z, n)
    name = nucleus_name(z, n)
    print(
        f"{name} in {n_orb} oscillator states per nucleon: exact energy "
        f"{exact['exact']:.6f} MeV, reference {exact['ref']:.6f} MeV"
    )
    t0 = time.perf_counter()
    runs = []
    try:
        for mapping in mappings:
            for ansatz_name in ansatzes:
                rec = optimize(
                    z, n, n_orb, mapping, ansatz_name, estimator, backend,
                    reps, starts, shots, maxiter, seed=seed,
                )  # fmt: skip
                n_evals = sum(len(h) for h in rec["history"])
                print(
                    f"  {mapping:>13} {ansatz_name:>7}: error "
                    f"{rec['energy'] - exact['exact']:+.2e} MeV "
                    f"({rec['params']} angles, {n_evals} evaluations)"
                )
                runs.append(rec)
    finally:
        if session is not None:
            session.close()
    return {
        "nucleus": name,
        "z": z,
        "n": n,
        "n_orb": n_orb,
        "backend": backend.name,
        "reps": reps,
        "starts": starts,
        "shots": shots,
        "seconds": time.perf_counter() - t0,
        "exact": exact,
        "runs": runs,
    }
