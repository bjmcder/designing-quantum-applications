#!/usr/bin/env python3
"""Retrieve results for a previously submitted IBM Quantum job.

Use this if 04_test_quantum.py --hardware lost its connection while it waited in the
hardware queue. The job keeps running on the IBM servers, whether or not
anything is connected to watch it, and this script can fetch it again by its
job ID.

With no arguments, retrieves the most recently submitted job (saved
locally by 04_test_quantum.py, by 06_test_notebook.ipynb, or by a hardware
run in Unit 1 or 2). Pass a
job ID directly to retrieve any other job you have access to.

The script prints every PUB result of the job, in submission order: counts
for a Sampler job, and expectation values with standard errors for an
Estimator job.
"""

import argparse
import sys

from qiskit_ibm_runtime import QiskitRuntimeService

from _job_state import (
    DEFAULT_POLL_INTERVAL,
    job_has_ended,
    load_last_job,
    print_pub_results,
    wait_for_job,
)


def circuit_names(job) -> list | None:
    """Return the name of the circuit in each PUB of a job, if available.

    Parameters
    ----------
    job
        A Qiskit Runtime job.

    Returns
    -------
    list or None
        One name (or None) per PUB, in submission order. None if the job
        inputs cannot be read.
    """
    try:
        pubs = job.inputs["pubs"]
    except Exception:  # noqa: BLE001 - names are optional
        return None
    names = []
    for pub in pubs:
        circuit = pub[0] if isinstance(pub, (list, tuple)) else pub
        name = getattr(circuit, "name", None)
        names.append(name if isinstance(name, str) else None)
    return names


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser.

    Returns
    -------
    argparse.ArgumentParser
        The configured argument parser for job retrieval.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Retrieve results for a previously submitted IBM Quantum job."
        ),
    )
    parser.add_argument(
        "job_id",
        nargs="?",
        help="Job ID to retrieve. If omitted, uses the most recently "
        "submitted hardware job (saved by 04_test_quantum.py --hardware or "
        "by a hardware run in Unit 1 or 2).",
    )
    parser.add_argument(
        "--name",
        help="Name of the saved account to use. Defaults to whichever "
        "account submitted the job, if known, otherwise 'default'.",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=DEFAULT_POLL_INTERVAL,
        help=f"Seconds between status/queue checks while waiting "
        f"(default: {DEFAULT_POLL_INTERVAL}).",
    )
    return parser


def main() -> int:
    """Retrieve results for a previously submitted IBM Quantum job.

    Returns
    -------
    int
        Exit code: 0 on success, 1 if retrieval or connection failed.
    """
    parser = build_parser()
    args = parser.parse_args()

    job_id = args.job_id
    account_name = args.name

    if job_id is None:
        last_job = load_last_job()
        if last_job is None:
            parser.error(
                "no job ID given, and no locally saved job was found. "
                "Run uv run 00-Setup-Start-Here/04_test_quantum.py --hardware "
                "first, or pass a job ID directly."
            )
        job_id = last_job["job_id"]
        account_name = account_name or last_job.get("account_name")
        print(
            f"Using most recently submitted job: {job_id} "
            f"(submitted {last_job.get('submitted_at', 'at an unknown time')})"
        )

    account_name = account_name or "default"

    try:
        service = QiskitRuntimeService(name=account_name)
        job = service.job(job_id)
    except Exception as exc:  # noqa: BLE001 - report connection failure
        print(f"Could not retrieve job '{job_id}': {exc}")
        return 1

    backend = job.backend()
    backend_name = backend.name if backend else "?"
    print(f"Job {job_id} on {backend_name}: status = {job.status()}")

    if not job.in_final_state():
        interval = args.poll_interval
        print(f"Job is still queued or running (checking every {interval}s)...")

    try:
        result = wait_for_job(job, backend, poll_interval=args.poll_interval)
    except (KeyboardInterrupt, Exception) as exc:
        if not isinstance(exc, KeyboardInterrupt) and job_has_ended(job):
            # job.result() raises for a failed or canceled job. That job is
            # not running, so retrieving it again gives the same error.
            print(
                f"\nJob {job_id} ended with status {job.status()} and gave "
                f"no result: {exc}"
            )
            return 1
        if isinstance(exc, KeyboardInterrupt):
            cause = "Canceled."
        else:
            cause = f"Lost connection: {exc}"
        print(
            f"\n{cause} The job is still running on the IBM servers. It "
            "does not need this script to stay connected. Try again "
            "later. From the repo root, run:\n"
            f"  uv run 00-Setup-Start-Here/05_retrieve_job.py {job_id}"
        )
        return 1

    print_pub_results(result, circuit_names(job))
    return 0


if __name__ == "__main__":
    sys.exit(main())
