"""Shared helpers for saving and loading the last submitted hardware job.

This file is not a numbered teaching script. Scripts 04_test_quantum.py and
05_retrieve_job.py, notebook 06_test_notebook.ipynb, and the hardware helpers
of Units 1 and 2 use it, so all of them agree on where the job state is saved
and how a PUB result is turned into counts.
"""

import json
import time
from datetime import datetime
from pathlib import Path

STATE_FILE = Path(__file__).parent / ".last_job.json"

DEFAULT_POLL_INTERVAL = 20


def save_last_job(job_id: str, backend_name: str, account_name: str) -> None:
    """Save the last submitted hardware job to a local JSON file.

    Parameters
    ----------
    job_id : str
        The IBM Quantum job ID.
    backend_name : str
        Name of the backend the job was submitted to.
    account_name : str
        Name of the saved account used for submission.

    Returns
    -------
    None
    """
    STATE_FILE.write_text(
        json.dumps(
            {
                "job_id": job_id,
                "backend": backend_name,
                "account_name": account_name,
                "submitted_at": datetime.now().isoformat(timespec="seconds"),
            },
            indent=2,
        )
    )


def load_last_job() -> dict | None:
    """Load the last submitted hardware job from the local state file.

    Returns
    -------
    dict or None
        Dictionary containing job_id, backend, account_name, and submitted_at,
        or None if no saved job exists or the file is corrupted.
    """
    if not STATE_FILE.exists():
        return None
    try:
        return json.loads(STATE_FILE.read_text())
    except json.JSONDecodeError:
        return None


def extract_counts(pub_result) -> tuple[str, dict]:
    """Extract measurement counts from a PUB result.

    Retrieves counts without assuming a specific classical register name,
    making the function flexible across different circuit definitions.

    Parameters
    ----------
    pub_result
        A Qiskit PUB (primitive unified bloc) result object.

    Returns
    -------
    tuple[str, dict]
        A tuple of (register_name: str, counts: dict) where counts maps
        bitstrings to their measurement frequencies.
    """
    register_name, bit_array = next(iter(pub_result.data.items()))
    return register_name, bit_array.get_counts()


def print_pub_results(result, names=None) -> None:
    """Print every PUB result of a job, one block per PUB.

    A job can carry many PUBs (one per circuit). For each PUB this prints
    its index, the circuit name when it is known, and each data field:
    counts for a Sampler result (one dictionary per classical register),
    or the array of values for an Estimator result (``evs``, ``stds``).

    Parameters
    ----------
    result
        The result of a finished job (one entry per PUB, in submission order).
    names : list of str or None, optional
        Circuit name for each PUB, in the same order. Use None when the
        names are not known.

    Returns
    -------
    None
    """
    print(f"The job has {len(result)} PUB result(s).")
    for index, pub_result in enumerate(result):
        name = None
        if names is not None and index < len(names):
            name = names[index]
        header = f"PUB {index}" + (f" ({name})" if name else "")
        print(header + ":")
        for field, value in pub_result.data.items():
            if hasattr(value, "get_counts"):
                print(f"  counts ({field}): {value.get_counts()}")
            else:
                print(f"  {field}: {value}")


def job_has_ended(job) -> bool:
    """Return True if the job is in a final state (done, failed, or canceled).

    Parameters
    ----------
    job
        A submitted Qiskit Runtime job object.

    Returns
    -------
    bool
        True if the job has ended. False if it is still queued or running,
        or if its status cannot be read (for example, the connection is lost).
    """
    try:
        return bool(job.in_final_state())
    except Exception:  # noqa: BLE001 - no status means: assume still running
        return False


def wait_for_job(job, backend=None, poll_interval: int = DEFAULT_POLL_INTERVAL):
    """Poll a job until it reaches a final state, printing status updates.

    The IBM Runtime API does not give the position of this job in the queue
    (an older version of the API did). The closest available signal is the
    number of jobs that wait on the backend in total, which is printed here.
    Propagates KeyboardInterrupt or connection failures so the caller can
    implement recovery instructions with the job ID.

    Parameters
    ----------
    job
        The submitted Qiskit Runtime job object.
    backend : optional
        The backend object (for retrieving pending job count). If None,
        status is printed without queue information.
    poll_interval : int, optional
        Seconds to wait between status checks (default: DEFAULT_POLL_INTERVAL).

    Returns
    -------
    Result
        The finished job's result object.

    Raises
    ------
    KeyboardInterrupt
        If the user interrupts while waiting.
    Exception
        If a connection error occurs while checking job status.
    """
    last_status = None
    while not job.in_final_state():
        status = job.status()
        pending = None
        if backend is not None:
            try:
                pending = backend.status().pending_jobs
            except Exception:
                pending = None

        if pending is not None:
            print(
                f"  status: {status}, {pending} job(s) pending on "
                f"{backend.name}"
            )
        elif status != last_status:
            print(f"  status: {status}")
        last_status = status

        time.sleep(poll_interval)

    status = job.status()
    print(f"  status: {status}")
    return job.result()
