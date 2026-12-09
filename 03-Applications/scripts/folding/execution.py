"""Execution: build the QAOA loop and run the lattice folding example.

The variational loop:

    1. A classical optimizer (COBYLA) proposes the QAOA angles (beta, gamma).
    2. The Estimator runs the circuit and returns the average energy <H>.
    3. The optimizer lowers <H> and goes back to step 1.

Because the landscape has many local minima, the loop is restarted from a
few random points. The best angles found are then used to sample the circuit,
and the counts go to analysis.py.

Called from main.py. With no backend name it runs on the Aer simulator.
With one it runs on IBM hardware inside a single Session, with the default
saved IBM account.

Seeds: main.py passes one seed (SEED = 1 by default). One generator made from
it gives the transpiler seed, the starting angles, and a child seed for
every Aer Estimator PUB and every Aer Sampler call, so a rerun prints the
same numbers. The Aer primitives run on one thread (AER_OPTIONS), because
several threads change the numbers of large circuits from run to run. A
hardware run is never reproducible by seed.
"""

import time

import numpy as np
from encoding import build_ansatz
from ops import build_hamiltonian
from qiskit.primitives import PrimitiveResult
from qiskit.primitives.containers.estimator_pub import EstimatorPub
from qiskit.primitives.primitive_job import PrimitiveJob
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2 as AerEstimator
from qiskit_aer.primitives import SamplerV2 as AerSampler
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


class SeededSampler(AerSampler):
    """Aer SamplerV2 that takes a fresh seed from ``rng`` on every run() call."""

    def __init__(
        self, rng: np.random.Generator, *, default_shots=1024, options=None
    ):
        super().__init__(default_shots=default_shots, options=options)
        self._rng = rng
        self._init_options = options

    def run(self, pubs, *, shots=None):
        # A new inner sampler per call fixes the seed now, in program order.
        inner = AerSampler(
            default_shots=self.default_shots,
            seed=child_seed(self._rng),
            options=self._init_options,
        )
        return inner.run(pubs, shots=shots)


def get_primitives(backend_name: str | None, rng: np.random.Generator):
    """Create the backend, the Estimator, the Sampler and, on hardware, a Session.

    Args:
        backend_name: IBM backend name, or None for the Aer simulator.
        rng: The run's generator. The Aer primitives draw their seeds
            from it. Hardware ignores it.

    Returns:
        (backend, estimator, sampler, session). The session is None on the
        simulator.
    """
    if backend_name is None:
        return (
            AerSimulator(),
            SeededEstimator(rng, options=AER_OPTIONS),
            SeededSampler(rng, options=AER_OPTIONS),
            None,
        )
    # Only hardware runs need qiskit_ibm_runtime and a saved IBM account.
    # QiskitRuntimeService() with no arguments uses the default saved account.
    from qiskit_ibm_runtime import (
        EstimatorV2,
        QiskitRuntimeService,
        SamplerV2,
        Session,
    )

    backend = QiskitRuntimeService().backend(backend_name)
    # A Session keeps our place at the front of the queue for the whole loop.
    # Without it, every step (which needs the previous result) would wait in
    # line again.
    session = Session(backend=backend)
    return backend, EstimatorV2(mode=session), SamplerV2(mode=session), session


def run_qaoa(estimator, circuit, hamiltonian, x0, shots: int, maxiter: int):
    """Minimize <H>(theta) with COBYLA.

    Args:
        estimator: Estimator primitive that returns <H>.
        circuit: Transpiled QAOA circuit.
        hamiltonian: Cost Hamiltonian on the same qubit layout as ``circuit``.
        x0: Starting angles (beta, gamma) in radians.
        shots: Sets the Estimator precision 1/sqrt(shots) of each energy.
        maxiter: Maximum optimizer iterations.

    Returns:
        (optimizer result, list of every energy evaluated).
    """
    history = []
    # The Estimator takes a target standard error rather than a shot count.
    # For an observable with values near +-1, N shots give about 1 / sqrt(N).
    precision = 1 / np.sqrt(shots)

    def cost(theta):
        """Energy at the angles ``theta``, recorded in ``history``."""
        job = estimator.run([(circuit, hamiltonian, theta, precision)])
        history.append(float(job.result()[0].data.evs))
        return history[-1]

    result = minimize(cost, x0, method="COBYLA", options={"maxiter": maxiter})
    return result, history


def run(
    sequence,
    grid,
    encoding,
    backend_name=None,
    reps=2,
    starts=3,
    shots=4096,
    maxiter=150,
    *,
    seed,
) -> dict:
    """Optimize the QAOA circuit, sample it, and return the results.

    Args:
        sequence: Chain of H and P beads.
        grid: Grid size, such as (2, 3).
        encoding: Bit code, one of ``encoding.ENCODINGS``.
        backend_name: IBM backend name, or None for the Aer simulator.
        reps: Number of QAOA layers p.
        starts: Random restarts of the optimizer.
        shots: Sets the Estimator precision 1/sqrt(shots) in the loop, and
            is the number of shots of the final sampling.
        maxiter: Maximum optimizer iterations per restart.
        seed: Seed of the run's generator: the transpiler seed, the
            starting angles, and the seeds of the Aer Estimator and Sampler.

    Returns:
        The settings, the energy history of every restart, the best angles,
        and the sampled counts, as ``analysis.analyze`` expects.
    """
    hamiltonian, cards, _ = build_hamiltonian(encoding, sequence, grid)
    ansatz = build_ansatz(hamiltonian, cards, encoding, reps)
    rng = np.random.default_rng(seed)
    backend, estimator, sampler, session = get_primitives(backend_name, rng)

    pm = generate_preset_pass_manager(
        backend=backend, optimization_level=3, seed_transpiler=child_seed(rng)
    )
    # Transpile once: pick physical qubits and rewrite the gates into the
    # backend's native set. The angles stay symbolic, so this serves every
    # step of the loop. The Hamiltonian must follow the same qubit layout.
    isa = pm.run(ansatz)
    isa_h = hamiltonian.apply_layout(isa.layout)
    print(
        f"{encoding}: {isa.num_qubits} qubits, depth {isa.depth()}, "
        f"{isa.num_nonlocal_gates()} two-qubit gates on {backend.name}"
    )

    t0 = time.perf_counter()
    best, history = None, []
    try:
        for s in range(starts):
            # QAOAAnsatz orders its parameters beta_0..beta_(p-1), then
            # gamma_0..gamma_(p-1). Small gamma and moderate beta is a
            # common starting point.
            x0 = np.concatenate(
                [rng.uniform(0, np.pi / 2, reps), rng.uniform(0, 0.5, reps)]
            )
            result, hist = run_qaoa(estimator, isa, isa_h, x0, shots, maxiter)
            print(
                f"  start {s}: best <H> = {min(hist):+.3f} "
                f"({len(hist)} evaluations)"
            )
            history.append(hist)
            if best is None or result.fun < best.fun:
                best = result
        # Fix the best angles, add measurements, and sample the circuit.
        measured = ansatz.assign_parameters(best.x)
        measured.measure_all()
        counts = (
            sampler.run([pm.run(measured)], shots=shots)
            .result()[0]
            .data.meas.get_counts()
        )
    finally:
        if session is not None:
            session.close()

    return {
        "encoding": encoding,
        "backend": backend.name,
        "sequence": sequence,
        "grid": list(grid),
        "reps": reps,
        "shots": shots,
        "seconds": time.perf_counter() - t0,
        "theta": best.x.tolist(),
        "history": history,
        "counts": counts,
    }
