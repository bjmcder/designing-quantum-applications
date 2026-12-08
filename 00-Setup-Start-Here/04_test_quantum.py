#!/usr/bin/env python3
"""Run a Bell state on the Aer simulator, and on IBM hardware if asked.

A guided walkthrough of the modern Qiskit Runtime workflow: named
registers, a named circuit, PUBs, samplers, job submission and retrieval, and
post-processing of raw shot data into counts. No plotting here.

Run with no arguments to run only on the local Aer simulator. Add --hardware
to also run the same circuit on the IBM backend of the class. Every course
script and notebook that runs circuits uses the same rule: the simulator by
default, hardware only when you ask for it.

The hardware queue can be long, so while it waits this script prints a
status and queue update every few seconds (see --poll-interval). The job ID is
also saved locally as soon as the job is submitted. If this script loses its
connection (or you close your laptop) while it waits, the job keeps running
on the IBM servers. Get its result later with
00-Setup-Start-Here/05_retrieve_job.py, and do not submit the job again.
"""

import argparse
import logging
import sys
import time

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer.primitives import SamplerV2 as AerSampler
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_ibm_runtime import SamplerV2 as RuntimeSampler

from _job_state import (
    DEFAULT_POLL_INTERVAL,
    extract_counts,
    job_has_ended,
    save_last_job,
    wait_for_job,
)

logging.basicConfig(
    level=logging.WARN,
    format="[%(levelname)-8s] %(name)s: %(message)s",
)
# Suppress harmless Qiskit warnings about instance discovery
logging.getLogger("qiskit_runtime_service").setLevel(logging.ERROR)

SEED = 1  # default seed of the one random generator (see --seed)
DEFAULT_SHOTS = 10000
HARDWARE_BACKEND = "ibm_rensselaer"
PREFERRED_INSTANCE = "MANE-4960-dedicated"


def build_bell_circuit() -> QuantumCircuit:
    """Build a Bell state quantum circuit with named registers.

    Constructs a two-qubit circuit that creates an entangled Bell state
    (|00⟩ + |11⟩)/√2 and measures both qubits.

    Returns
    -------
    QuantumCircuit
        A named Bell state circuit with 2 qubits and 2 classical bits.
    """
    # Step 1: Create named registers. A named register gives a readable name
    # in the circuit diagram and in the post-processing results
    # (pub_result.data.meas), in place of a generic name such as "c0".
    qubits = QuantumRegister(2, name="q")
    bits = ClassicalRegister(2, name="meas")

    # Step 2: Create a named circuit, built from those registers.
    circuit = QuantumCircuit(qubits, bits, name="bell_state")

    # Step 3: Create the Bell state itself. H puts qubit 0 into superposition,
    # then CX entangles it with qubit 1.
    circuit.h(qubits[0])
    circuit.cx(qubits[0], qubits[1])
    circuit.measure(qubits, bits)

    return circuit


def run_on_aer(
    circuit: QuantumCircuit, shots: int, rng: np.random.Generator
) -> dict:
    """Run a quantum circuit on the Aer simulator.

    Parameters
    ----------
    circuit : QuantumCircuit
        The quantum circuit to simulate.
    shots : int
        Number of shots (repetitions) for sampling.
    rng : numpy.random.Generator
        The random generator of the run. It gives the seed of the sampler,
        so the same seed gives the same counts.

    Returns
    -------
    dict
        Dictionary mapping bitstrings to their measurement counts.
    """
    print(
        f"\n--- Running on a perfect (noiseless) Aer simulator, "
        f"{shots} shots ---"
    )
    start_time = time.perf_counter()

    # Step 4: a PUB (primitive unified bloc) is what you hand to a sampler.
    # A PUB is a tuple of (circuit, [parameter values], [shots]). Here it
    # holds only the circuit, because the Bell circuit has no parameters.
    pub = (circuit,)

    # Step 5: create the sampler. qiskit_aer.primitives.SamplerV2 samples
    # locally against an ideal, noiseless simulator by default. It has no
    # hardware noise, so counts should split ~50/50 between "00" and "11".
    sampler = AerSampler(seed=int(rng.integers(2**31 - 1)))

    # Step 6: submit the job, then retrieve its result.
    job = sampler.run([pub], shots=shots)
    # The Aer job ID is random, so it is not printed: two runs with the same
    # seed then print the same text.
    print("Submitted the job to the Aer simulator.")
    result = job.result()

    # Step 7: post-process. pub_result.data.<classical register name> is a
    # BitArray of raw shot outcomes; get_counts() collapses it into a
    # bitstring -> count dictionary.
    pub_result = result[0]
    _, counts = extract_counts(pub_result)

    elapsed = time.perf_counter() - start_time
    print(f"\n*** Simulator job completed! ***")
    print(f"Counts: {counts}")
    print(f"Elapsed time: {elapsed:.2f}s")
    return counts


def run_on_hardware(
    circuit: QuantumCircuit,
    shots: int,
    backend_name: str,
    account_name: str,
    rng: np.random.Generator,
    preferred_instance: str = PREFERRED_INSTANCE,
    poll_interval: int = DEFAULT_POLL_INTERVAL,
) -> dict | None:
    """Run a quantum circuit on IBM hardware via Qiskit Runtime.

    Transpiles the circuit for the target backend, submits the job, and waits
    for results. The job ID is saved to disk for recovery if interrupted.

    Parameters
    ----------
    circuit : QuantumCircuit
        The quantum circuit to run.
    shots : int
        Number of shots (repetitions) for sampling.
    backend_name : str
        Name of the IBM backend (for example, "ibm_rensselaer").
    account_name : str
        Name of the saved IBM Quantum account.
    rng : numpy.random.Generator
        The random generator of the run. It gives the seed of the transpiler.
        A hardware run is never reproducible by seed, because the device
        noise changes from run to run.
    preferred_instance : str, optional
        Instance name to warn about if not active (default: PREFERRED_INSTANCE).
    poll_interval : int, optional
        Seconds between status checks (default: DEFAULT_POLL_INTERVAL).

    Returns
    -------
    dict or None
        Dictionary mapping bitstrings to counts if successful, None if the
        connection failed or the job was interrupted.
    """
    print(
        f"\n--- Running on IBM hardware backend '{backend_name}', "
        f"{shots} shots ---"
    )
    start_time = time.perf_counter()

    try:
        service = QiskitRuntimeService(name=account_name)
        backend = service.backend(backend_name)
    except Exception as exc:  # noqa: BLE001 - report connection failure
        print(f"Could not reach backend '{backend_name}': {exc}")
        print(
            "Check that you saved a token with "
            "uv run 00-Setup-Start-Here/02_save_token.py. Then run "
            "uv run 00-Setup-Start-Here/03_check_token.py to see which "
            "instances (and backends) you have access to. If the class "
            "backend has a different name, pass it with: "
            "--hardware --backend <name>"
        )
        return None

    print(f"Connected to {backend.name} ({backend.num_qubits} qubits)")

    # Warn (do not block) if not on the preferred priority-queue instance.
    # Using a different instance just means longer wait times.
    # active_account()["instance"] is a CRN, not a friendly name, so look up
    # the matching name from the account's list of available instances.
    active_crn = service.active_account()["instance"]
    active_instance = next(
        (inst["name"] for inst in service.instances() if inst["crn"] == active_crn),
        active_crn,
    )
    if active_instance != preferred_instance:
        print(
            f"** Note **  You are using instance '{active_instance}', not the "
            f"preferred instance '{preferred_instance}'. Your job may "
            "wait longer in the queue than necessary.\n"
            "To switch instances:\n"
            "  1. Run: uv run 00-Setup-Start-Here/02_save_token.py "
            f"--instance \"{preferred_instance}\" --overwrite\n"
            "  2. Run this script again with --hardware"
        )

    # Extra step, only needed for real hardware: convert to an ISA
    # (Instruction Set Architecture) circuit that is transpiled into this
    # backend's actual basis gates and qubit connectivity. The simulator
    # above skipped this because it supports every gate directly and has
    # no connectivity restrictions.
    transpile_start = time.perf_counter()
    pass_manager = generate_preset_pass_manager(
        backend=backend,
        optimization_level=1,
        seed_transpiler=int(rng.integers(2**31 - 1)),
    )
    isa_circuit = pass_manager.run(circuit)
    transpile_time = time.perf_counter() - transpile_start
    print(f"Transpiled circuit in {transpile_time:.2f}s")

    # Steps 4-5 again, this time targeting real hardware: same PUB shape,
    # but the sampler now runs in "backend mode" against the IBM backend.
    pub = (isa_circuit,)
    sampler = RuntimeSampler(mode=backend)

    # Step 6: submit, then retrieve. Save the job ID to disk *before*
    # waiting. The queue can be long, and the job keeps running on IBM's
    # servers even if this script's connection drops while it waits.
    job = sampler.run([pub], shots=shots)
    save_last_job(job.job_id(), backend.name, account_name)
    print(f"Submitted job {job.job_id()} on {backend.name}.")
    print(
        "If this script is interrupted, run this from the repo root to "
        "retrieve the result later:\n"
        "  uv run 00-Setup-Start-Here/05_retrieve_job.py"
    )
    print(f"Waiting for job results (checking every {poll_interval}s)...")

    try:
        result = wait_for_job(job, backend, poll_interval=poll_interval)
    except (KeyboardInterrupt, Exception) as exc:
        if not isinstance(exc, KeyboardInterrupt) and job_has_ended(job):
            # job.result() raises for a failed or canceled job. That job is
            # not running, so do not tell the student to retrieve it later.
            print(
                f"\nThe job (id: {job.job_id()}) ended with status "
                f"{job.status()} and gave no result: {exc}"
            )
            return None
        if isinstance(exc, KeyboardInterrupt):
            cause = "Canceled."
        else:
            cause = f"Lost connection: {exc}"
        print(
            f"\n{cause} The job (id: {job.job_id()}) is still running on the "
            "IBM servers. It does not need this script to stay connected.\n"
            "To get the result:\n"
            "  1. Reconnect (if needed), then open a terminal in the repo root.\n"
            "  2. Run:\n"
            "       uv run 00-Setup-Start-Here/05_retrieve_job.py\n"
            "     (or:  uv run 00-Setup-Start-Here/05_retrieve_job.py "
            f"{job.job_id()})\n"
            "  3. The script reconnects, shows the job status, and waits "
            "for the job to finish if needed."
        )
        return None

    # Step 7: post-process, exactly as with the Aer result above.
    pub_result = result[0]
    _, counts = extract_counts(pub_result)

    elapsed = time.perf_counter() - start_time
    print(f"\n*** Hardware job completed! ***")
    print(f"Counts: {counts}")
    print(f"Total elapsed time: {elapsed:.2f}s")
    return counts


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser.

    Returns
    -------
    argparse.ArgumentParser
        The configured argument parser for running quantum circuits.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Build a Bell state and run it on the Aer simulator. "
            "Add --hardware to also run it on IBM hardware."
        ),
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=DEFAULT_SHOTS,
        help=f"Shots per run (default: {DEFAULT_SHOTS}).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=SEED,
        help=f"Seed of the random generator (default: {SEED}).",
    )
    parser.add_argument(
        "--hardware",
        action="store_true",
        help="Also run on IBM hardware (default: Aer simulator only).",
    )
    parser.add_argument(
        "--backend",
        default=None,
        help=(
            "Name of the IBM device that --hardware uses "
            f"(default: {HARDWARE_BACKEND}). Without --hardware it is ignored."
        ),
    )
    parser.add_argument(
        "--name",
        default="default",
        help="Name of the saved account to use (default: 'default').",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=DEFAULT_POLL_INTERVAL,
        help=(
            f"Seconds between status/queue checks while waiting on "
            f"hardware (default: {DEFAULT_POLL_INTERVAL})."
        ),
    )
    return parser


def main() -> int:
    """Build a Bell state and run it on Aer, and on IBM hardware if asked.

    Returns
    -------
    int
        Exit code: always 0 (failures are reported but do not block completion).
    """
    parser = build_parser()
    args = parser.parse_args()
    if args.backend is not None and not args.hardware:
        msg = "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
        print(msg)
    backend_name = args.backend or HARDWARE_BACKEND
    rng = np.random.default_rng(args.seed)
    overall_start = time.perf_counter()

    circuit_start = time.perf_counter()
    circuit = build_bell_circuit()
    circuit_time = time.perf_counter() - circuit_start
    print(f"Circuit built in {circuit_time:.2f}s")
    print("Circuit:")
    print(circuit.draw(output="text"))

    aer_counts = run_on_aer(circuit, args.shots, rng)

    hardware_counts = None
    if args.hardware:
        hardware_counts = run_on_hardware(
            circuit,
            args.shots,
            backend_name,
            args.name,
            rng,
            poll_interval=args.poll_interval,
        )

    overall_time = time.perf_counter() - overall_start
    print("\n=== Summary ===")
    print(f"Aer (ideal) counts:       {aer_counts}")
    if hardware_counts is not None:
        print(f"{backend_name} counts: {hardware_counts}")
    elif args.hardware:
        print(f"{backend_name}: run failed or was unreachable (see above).")
    else:
        print(
            "Hardware run skipped. To run the same circuit on IBM hardware:\n"
            "  uv run 00-Setup-Start-Here/04_test_quantum.py --hardware"
        )
    print(f"\nTotal program time: {overall_time:.2f}s")

    return 0


if __name__ == "__main__":
    sys.exit(main())
