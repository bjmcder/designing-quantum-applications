"""Shared helpers for the algorithm scripts in this folder.

This file is not an algorithm. It holds the code every script needs in order
to run its circuits, so each algorithm file can stay focused on the physics.

Each algorithm script does two things:

1. Builds one or more named circuits.
2. Writes a small ``report`` function that prints what a run of those
   circuits means (for example, "the hidden string is 101").

``run_experiments`` then runs every circuit on the noiseless Aer simulator
and, only if you ask for hardware, on IBM hardware. A script asks with the
--hardware option, and a notebook asks with ``use_hardware=True`` in its
SETTINGS cell. Both are off by default. For each backend it does this:

1. Transpile every circuit for that backend (``build_pubs``).
2. Wrap each transpiled circuit in a PUB, one PUB per circuit.
3. Submit ALL the PUBs together as a single job. One job means one wait in
   the hardware queue, however many circuits you have.
4. Read the result: entry ``i`` belongs to circuit ``i`` (``counts_by_name``).

Simulator runs are reproducible. Each notebook and script has one constant
SEED and makes one random generator from it: a notebook with
``rng = np.random.default_rng(SETTINGS.seed)``, where ``SETTINGS.seed`` is
SEED, and a script with ``np.random.default_rng(args.seed)``, where --seed
defaults to SEED. The simulator's Sampler takes a fresh seed from that
generator on every call, and its Estimator (used by vqa.py and qaoa.py) takes
one for every PUB. So a second run prints the same numbers, while two calls in
one run still get different random noise. The transpiler needs no seed on the
simulator, because the simulator has no qubit connections to route around. A
run on hardware is never reproducible by seed.

The hardware steps are the same ones taught in
``00-Setup-Start-Here/04_test_quantum.py``: transpile, submit, save the job ID,
wait, and read the counts. If a hardware run is interrupted, recover the job
with ``00-Setup-Start-Here/05_retrieve_job.py``.

A note on reading results: Qiskit prints bitstrings with qubit 0 on the
*right*. For example, the counts key ``"101"`` means qubit 2 = 1, qubit 1 = 0,
qubit 0 = 1.
"""

import argparse
import logging
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import PrimitiveResult
from qiskit.primitives.containers.estimator_pub import EstimatorPub
from qiskit.primitives.primitive_job import PrimitiveJob
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2 as AerEstimator
from qiskit_aer.primitives import SamplerV2 as AerSampler
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_ibm_runtime import SamplerV2 as RuntimeSampler

# The folder name "00-Setup-Start-Here" cannot be imported as a package (it
# contains hyphens), so add it to the import path and import the file directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00-Setup-Start-Here"))
from _job_state import (
    DEFAULT_POLL_INTERVAL,
    extract_counts,
    save_last_job,
    wait_for_job,
)

logging.basicConfig(
    level=logging.WARNING, format="[%(levelname)-8s] %(name)s: %(message)s"
)
# Suppress harmless Qiskit warnings about instance discovery
logging.getLogger("qiskit_runtime_service").setLevel(logging.ERROR)

DEFAULT_SHOTS = 4096
DEFAULT_BACKEND = "ibm_rensselaer"
PREFERRED_INSTANCE = "MANE-4960-dedicated"
IGNORED_BACKEND_MESSAGE = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."
)
ALSO_HARDWARE_HELP = "Also run on IBM hardware (default: only the Aer simulator)."



def child_seed(rng: np.random.Generator) -> int:
    """Draw one seed for one simulator call from the run's generator ``rng``."""
    return int(rng.integers(2**31 - 1))


def display_path(path) -> str:
    """Return ``path`` relative to the current folder, or in full if that fails.

    On Windows, ``os.path.relpath`` raises ValueError when ``path`` is on a
    different drive from the current folder. The file is already saved then,
    so the full path is printed instead of a traceback.
    """
    try:
        return os.path.relpath(path)
    except ValueError:
        return str(Path(path).resolve())


class SeededSampler(AerSampler):
    """Aer SamplerV2 that takes a fresh seed from ``rng`` on every run() call.

    One fixed seed would repeat the same shots on every call. A fresh seed
    per call, drawn in program order, keeps the run reproducible and the calls
    independent.
    """

    def __init__(self, rng, *, default_shots=1024, options=None):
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


class SeededEstimator(AerEstimator):
    """Aer EstimatorV2 that gives every PUB its own seed from ``rng``.

    The Aer Estimator draws its noise for each PUB from the one seed it is
    given, so one fixed seed would give every call the same noise. A seed per
    PUB keeps them independent.
    """

    def __init__(self, rng, *, options=None):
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
                "run_options": {**self.options.run_options, "seed_simulator": seed},
            }
            results.append(AerEstimator(options=options)._run_pub(pub))
        return PrimitiveResult(results, metadata={"version": 2})


# A report function is called as report(where, circuit_name, counts), where
# `where` is "aer" or the hardware backend's name.
ReportFn = Callable[[str, str, dict], None]


class _ScriptParser(argparse.ArgumentParser):
    """An ArgumentParser that settles --backend after parsing.

    --backend only names the device. Without --hardware it has no effect, and
    the parser says so in one line. With --hardware and no --backend, the
    device is DEFAULT_BACKEND.
    """

    def parse_args(self, args=None, namespace=None):
        parsed = super().parse_args(args, namespace)
        if not parsed.use_hardware:
            if parsed.backend is not None:
                print(IGNORED_BACKEND_MESSAGE)
        elif parsed.backend is None:
            parsed.backend = DEFAULT_BACKEND
        return parsed


def make_parser(
    description: str,
    *,
    seed: int,
    hardware_help: str = ALSO_HARDWARE_HELP,
    poll_interval: bool = True,
    shots_help: str | None = None,
) -> argparse.ArgumentParser:
    """Create an argument parser with the options every script shares.

    Parameters
    ----------
    description : str
        Text shown at the top of ``--help``.
    seed : int
        Default of --seed: the script's own SEED constant.
    hardware_help : str, optional
        Help text of --hardware. The two variational scripts run on hardware
        *instead of* Aer, so they pass their own text.
    shots_help : str, optional
        Help text of --shots. The Estimator scripts pass their own text,
        because for the Estimator the setting is a precision, not a shot
        count.
    poll_interval : bool, optional
        Add --poll-interval (default True). The two variational scripts wait
        for each Runtime job with ``job.result()`` and never poll, so they
        pass False.

    Returns
    -------
    argparse.ArgumentParser
        A parser with --shots, --seed, --backend, --name, --hardware, and
        (unless ``poll_interval`` is False) --poll-interval. Each script adds
        its own algorithm options.
        Like the Unit 1 scripts, a script runs on Aer only unless you pass
        --hardware.
    """
    parser = _ScriptParser(description=description)
    parser.add_argument(
        "--shots",
        type=int,
        default=DEFAULT_SHOTS,
        help=shots_help
        or f"Shots (repeated runs) per circuit (default: {DEFAULT_SHOTS}).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=seed,
        help=(
            f"Seed of the random generator (default: {seed}). The same seed "
            "gives the same simulator results."
        ),
    )
    parser.add_argument(
        "--backend",
        default=None,
        help=(
            f"IBM backend to use with --hardware (default: {DEFAULT_BACKEND}). "
            "Without --hardware this option is ignored."
        ),
    )
    parser.add_argument(
        "--name", default="default", help="Saved account name (default: 'default')."
    )
    # The simulator is the default, as in the notebooks' SETTINGS cell.
    # --hardware sets use_hardware to True.
    parser.add_argument(
        "--hardware", dest="use_hardware", action="store_true", help=hardware_help
    )
    if poll_interval:
        parser.add_argument(
            "--poll-interval",
            type=int,
            default=DEFAULT_POLL_INTERVAL,
            help=f"Seconds between hardware status checks (default: {DEFAULT_POLL_INTERVAL}).",
        )
    return parser


def build_pubs(
    circuits: dict[str, QuantumCircuit], backend, show_depth: bool = False
) -> list[tuple]:
    """Transpile every circuit for a backend and wrap each one in a PUB.

    A PUB (Primitive Unified Bloc) is a tuple that starts with a circuit. Ours
    have no parameters, so each tuple holds only the circuit. A single job can
    carry many PUBs, so we make one per circuit and send them all together.

    Parameters
    ----------
    circuits : dict[str, QuantumCircuit]
        Circuits to run. Each must end with measurements.
    backend
        What to transpile for: ``AerSimulator()`` or an IBM backend. Real
        hardware only understands its own basis gates and qubit layout, so
        this step converts each circuit into an ISA (Instruction Set
        Architecture) circuit. The simulator accepts almost any gate, so
        little changes for Aer, but the call is the same.
    show_depth : bool, optional
        Print the circuit depth before and after transpiling.

    Returns
    -------
    list[tuple]
        One PUB per circuit, in the same order as ``circuits``.
    """
    pass_manager = generate_preset_pass_manager(backend=backend, optimization_level=1)
    pubs = []
    for name, circuit in circuits.items():
        isa_circuit = pass_manager.run(circuit)
        if show_depth:
            print(
                f"  {name}: depth {circuit.depth()} -> {isa_circuit.depth()}, "
                f"{isa_circuit.num_nonlocal_gates()} two-qubit gates"
            )
        pubs.append((isa_circuit,))
    return pubs


def counts_by_name(circuits: dict[str, QuantumCircuit], result) -> dict[str, dict]:
    """Match each PUB result back to the circuit it came from.

    Parameters
    ----------
    circuits : dict[str, QuantumCircuit]
        The same dictionary passed to ``build_pubs``.
    result
        The job's result. ``result[i]`` belongs to the i-th PUB, which was
        built from the i-th circuit.

    Returns
    -------
    dict[str, dict]
        Maps each circuit name to its counts (bitstring -> number of shots).
    """
    return {
        name: extract_counts(pub_result)[1]
        for name, pub_result in zip(circuits, result)
    }


def run_on_aer(
    circuits: dict[str, QuantumCircuit], shots: int, rng: np.random.Generator
) -> dict[str, dict]:
    """Run all circuits in one job on the noiseless Aer simulator.

    Parameters
    ----------
    circuits : dict[str, QuantumCircuit]
        Circuits to simulate, keyed by name. Each must end with measurements.
    shots : int
        Number of times to run each circuit.
    rng : numpy.random.Generator
        The run's one random generator. The Sampler draws its seed from it.

    Returns
    -------
    dict[str, dict]
        Maps each circuit name to its counts.
    """
    pubs = build_pubs(circuits, AerSimulator())
    job = SeededSampler(rng).run(pubs, shots=shots)
    return counts_by_name(circuits, job.result())


def connect(backend_name: str, account_name: str):
    """Connect to an IBM backend and warn if not on the preferred instance.

    Parameters
    ----------
    backend_name : str
        Name of the backend, for example "ibm_rensselaer".
    account_name : str
        Name of the saved IBM Quantum account.

    Returns
    -------
    backend or None
        The backend, or None if the connection failed.
    """
    try:
        service = QiskitRuntimeService(name=account_name)
        backend = service.backend(backend_name)
    except Exception as exc:  # noqa: BLE001 - report connection failure
        print(f"Could not reach backend '{backend_name}': {exc}")
        print(
            "Check that 00-Setup-Start-Here/02_save_token.py has been run, and "
            "run 03_check_token.py to see which backends you have access to. "
            "Pass a different backend with: --backend <name>"
        )
        return None

    print(f"Connected to {backend.name} ({backend.num_qubits} qubits)")

    # Using a different instance only means a longer wait in the queue, so
    # warn but do not stop. The active account stores an instance ID (a CRN),
    # so look up its friendly name before comparing.
    active_crn = service.active_account()["instance"]
    active_instance = next(
        (inst["name"] for inst in service.instances() if inst["crn"] == active_crn),
        active_crn,
    )
    if active_instance != PREFERRED_INSTANCE:
        print(
            f"** Note **  You are using instance '{active_instance}', not the "
            f"preferred instance '{PREFERRED_INSTANCE}'. Your job may wait "
            "longer in the queue than necessary."
        )
    return backend


def run_on_hardware(
    circuits: dict[str, QuantumCircuit],
    shots: int,
    backend,
    account_name: str,
    poll_interval: int = DEFAULT_POLL_INTERVAL,
) -> dict[str, dict] | None:
    """Run all circuits in ONE job on IBM hardware and wait for the result.

    Parameters
    ----------
    circuits : dict[str, QuantumCircuit]
        Circuits to run, keyed by name. Each must end with measurements.
    shots : int
        Number of times to run each circuit.
    backend
        The backend returned by ``connect``.
    account_name : str
        Saved account name, stored with the job ID for later retrieval.
    poll_interval : int, optional
        Seconds between status checks while waiting.

    Returns
    -------
    dict[str, dict] or None
        Maps each circuit name to its counts, or None if you stopped waiting,
        the job failed, or the connection dropped. After a dropped connection
        the job keeps running on IBM's servers and can be fetched with
        00-Setup-Start-Here/05_retrieve_job.py.
    """
    # Step 1 and 2: transpile every circuit and wrap each in a PUB.
    pubs = build_pubs(circuits, backend, show_depth=True)

    # Step 3: one job carries every PUB, so we wait in the queue only once.
    job = RuntimeSampler(mode=backend).run(pubs, shots=shots)
    # Save the job ID *before* waiting. The queue can be long, and the job
    # keeps running on IBM's servers even if this script loses its connection.
    save_last_job(job.job_id(), backend.name, account_name)
    print(
        f"Submitted ONE job ({job.job_id()}) carrying {len(pubs)} PUB(s) "
        f"on {backend.name}."
    )
    print(
        "If interrupted, retrieve it later with: "
        "uv run ../../00-Setup-Start-Here/05_retrieve_job.py"
    )

    try:
        result = wait_for_job(job, backend, poll_interval=poll_interval)
    except KeyboardInterrupt:
        print(
            f"\nStopped waiting. Job {job.job_id()} is still running on IBM's "
            "servers. Fetch it with: uv run "
            f"../../00-Setup-Start-Here/05_retrieve_job.py {job.job_id()}"
        )
        return None
    except Exception as exc:  # noqa: BLE001
        # Either the job itself failed, or we lost contact with IBM.
        try:
            status = str(job.status())
        except Exception:  # noqa: BLE001
            status = None
        if status in ("ERROR", "CANCELLED"):
            print(f"\nJob {job.job_id()} ended with status {status}: {exc}")
        else:
            print(
                f"\nLost connection: {exc}\nJob {job.job_id()} is probably "
                "still running on IBM's servers. Fetch it with: uv run "
                f"../../00-Setup-Start-Here/05_retrieve_job.py {job.job_id()}"
            )
        return None

    # Step 4: match each PUB's result back to its circuit.
    return counts_by_name(circuits, result)


def run_experiments(
    circuits: dict[str, QuantumCircuit],
    args,
    report: ReportFn,
    rng: np.random.Generator,
) -> int:
    """Run every circuit on Aer, then (only if requested) on IBM hardware.

    Each backend gets one job that carries all the circuits (one PUB each).

    Parameters
    ----------
    circuits : dict[str, QuantumCircuit]
        Circuits to run, keyed by a short name used in the report.
    args : object
        Any object with the attributes ``shots``, ``use_hardware``,
        ``backend``, ``name``, and ``poll_interval``: the parsed arguments of
        a script (built with ``make_parser``) or the ``SETTINGS`` namespace of
        a notebook.
    report : ReportFn
        Called once per circuit and backend to print what the counts mean.
    rng : numpy.random.Generator
        The run's one random generator, made from SEED. The simulator's
        Sampler draws its seed from it.

    Returns
    -------
    int
        Exit code: always 0 (a failed hardware run is reported, not fatal).
    """
    first = next(iter(circuits.values()))
    print(f"Example circuit ({first.name}):")
    print(first.draw(output="text"))

    print(f"\n--- Aer simulator (noiseless), {args.shots} shots ---")
    for name, counts in run_on_aer(circuits, args.shots, rng).items():
        report("aer", name, counts)

    if not args.use_hardware:
        return 0

    print(f"\n--- IBM hardware '{args.backend}', {args.shots} shots ---")
    backend = connect(args.backend, args.name)
    if backend is None:
        return 0
    start = time.perf_counter()
    all_counts = run_on_hardware(
        circuits, args.shots, backend, args.name, args.poll_interval
    )
    if all_counts is None:
        return 0
    for name, counts in all_counts.items():
        report(backend.name, name, counts)
    print(f"Elapsed: {time.perf_counter() - start:.1f}s")
    return 0
