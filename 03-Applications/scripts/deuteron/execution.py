"""Execution: run the variational loop for every (mapping, ansatz) pair.

The variational loop (VQE):

    1. A classical optimizer (COBYLA) proposes the ansatz angles theta.
    2. The Estimator runs the circuit and returns the energy <H>.
    3. The optimizer lowers <H> and goes back to step 1.

The loop is restarted from a few random points because the landscape has local
minima. Every pair of qubit mapping and ansatz gets the same budget and the
same random numbers, so the differences in the results come from the pair, not
from luck.

Called from main.py. With no backend name it runs on the Aer simulator, where
the energy is exact unless ``shots`` is set. With a backend name it runs on
IBM hardware inside a single Session, with the default saved IBM account.

Seeds: main.py passes one seed (SEED = 1 by default). The Aer Estimator takes
one child seed per energy from a generator made from it, so a rerun prints
the same numbers. Each pair also starts its own generator from the seed for
its starting angles and its transpiler seed, so every pair gets the same
starting angles. The Aer Estimator runs on one thread (AER_OPTIONS), because
several threads change the numbers of large circuits from run to run. A
hardware run is never reproducible by seed.
"""

import time

import numpy as np
from encoding import ANSATZES, build_ansatz, circuit_cost, initial_point
from ops import MAPPINGS, build_hamiltonian, check_states, exact_energies
from qiskit.primitives import PrimitiveResult
from qiskit.primitives.containers.estimator_pub import EstimatorPub
from qiskit.primitives.primitive_job import PrimitiveJob
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2 as AerEstimator
from scipy.optimize import minimize


# Aer spreads a large statevector (14 qubits or more) over several threads by
# default, and the order of the sums then changes the last digits of an energy
# from run to run. The optimizer amplifies those digits, so one thread keeps a
# rerun with the same seed identical.
AER_OPTIONS = {"backend_options": {"max_parallel_threads": 1}}


def child_seed(rng: np.random.Generator) -> int:
    """Draw one seed for one simulator call from the run's generator."""
    return int(rng.integers(2**31 - 1))


class SeededEstimator(AerEstimator):
    """Aer EstimatorV2 that gives every PUB its own seed from ``rng``.

    With one fixed seed, Aer would add the same noise to every energy. A new
    seed per PUB, drawn in program order, keeps the noise independent from
    one evaluation to the next and still makes a rerun print the same numbers.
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
        return AerSimulator(), SeededEstimator(rng, options=AER_OPTIONS), None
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
    result = minimize(
        energy,
        x0,
        method="COBYLA",
        options={"maxiter": maxiter},
        tol=1e-6,
    )
    return result.x, history


def optimize(
    n_states: int,
    mapping: str,
    ansatz_name: str,
    estimator,
    backend,
    reps: int = 2,
    starts: int = 3,
    shots: int = 0,
    maxiter: int = 300,
    *,
    seed: int,
) -> dict:
    """Run the loop for one (mapping, ansatz) pair.

    Args:
        n_states: Number of oscillator states.
        mapping: Qubit mapping, one of ``ops.MAPPINGS``.
        ansatz_name: Ansatz, one of ``encoding.ANSATZES``.
        estimator: Estimator primitive from ``get_primitives``.
        backend: Backend to transpile the circuits for.
        reps: Layers of the hardware-efficient ansatzes.
        starts: Random restarts of the optimizer.
        shots: Sets the Estimator precision 1/sqrt(shots) of each energy.
            0 gives exact energies on the simulator.
            Otherwise ``precision = 1 / sqrt(shots)`` is the target
            standard error of a +-1 observable. Aer adds noise of exactly
            that size to every energy. The true shot noise of <H> is larger,
            about precision times the size of the Pauli coefficients.
        maxiter: Maximum optimizer iterations per restart.
        seed: Seed of the starting angles and the transpiler. Each call
            starts a new generator from it, so every pair gets the same
            starting angles.

    Returns:
        The run record: problem size, circuit cost, energy history of every
        restart, best energy in MeV, and best angles.
    """
    hamiltonian = build_hamiltonian(n_states, mapping)
    ansatz = build_ansatz(ansatz_name, n_states, mapping, reps)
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
    if shots:
        # The smallest of many noisy energies is biased low, and it can even
        # fall below the true ground energy. Report a fresh estimate at the
        # best angles instead.
        job = estimator.run([(isa, isa_h, best_x, precision)])
        best_e = float(job.result()[0].data.evs)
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
    n_states: int = 8,
    mappings=MAPPINGS,
    ansatzes=ANSATZES,
    backend_name=None,
    reps: int = 2,
    starts: int = 3,
    shots: int = 0,
    maxiter: int = 300,
    *,
    seed: int,
) -> dict:
    """Optimize every (mapping, ansatz) pair.

    Args:
        n_states: Number of oscillator states, a power of two.
        mappings: Qubit mappings to try.
        ansatzes: Ansatzes to try.
        backend_name: IBM backend name, or None for the Aer simulator.
        reps: Layers of the hardware-efficient ansatzes.
        starts: Random restarts of the optimizer.
        shots: Sets the Estimator precision 1/sqrt(shots) of each energy,
            0 for exact energies on the simulator.
        maxiter: Maximum optimizer iterations per restart.
        seed: Seed of the run: the Aer Estimator noise and, for every
            pair, the starting angles.

    Returns:
        The settings, the exact energies, the run time, and one run record per
        pair, as ``analysis.analyze`` expects.
    """
    check_states(n_states)
    rng = np.random.default_rng(seed)
    backend, estimator, session = get_primitives(backend_name, rng)
    exact = exact_energies(n_states)
    print(
        f"{n_states} oscillator states: exact energy {exact['exact']:.6f} MeV, "
        f"reference |0> {exact['ref']:.6f} MeV"
    )
    t0 = time.perf_counter()
    runs = []
    try:
        for mapping in mappings:
            for name in ansatzes:
                rec = optimize(
                    n_states, mapping, name, estimator, backend,
                    reps, starts, shots, maxiter, seed=seed,
                )  # fmt: skip
                n_evals = sum(len(h) for h in rec["history"])
                print(
                    f"  {mapping:>8} {name:>7}: error "
                    f"{rec['energy'] - exact['exact']:+.2e} MeV "
                    f"({rec['params']} angles, {n_evals} evaluations)"
                )
                runs.append(rec)
    finally:
        if session is not None:
            session.close()
    return {
        "n_states": n_states,
        "backend": backend.name,
        "reps": reps,
        "starts": starts,
        "shots": shots,
        "seconds": time.perf_counter() - t0,
        "exact": exact,
        "runs": runs,
    }
