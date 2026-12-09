"""Entry point for the randomized benchmarking example.

    python randomized_benchmarking/main.py --hardware --qubit=0

Runs random sequences of single-qubit Clifford gates of several lengths,
fits the decay of the survival probability, and prints the error per
Clifford and the fidelity. It saves the data and a figure.

Without --hardware the circuits run on the Aer simulator with the noise of
ops.py and execution.py, so the fit can be checked against the built-in
error. With --hardware they run on the IBM device named by --backend
(default ibm_rensselaer), with the default saved IBM account. On hardware
choose the longest sequence so that the survival
probability falls most of the way to its floor (0.5 for one qubit).
"""

import argparse
import json
import sys
from pathlib import Path

from analysis import analyze
from execution import run
from ops import LENGTHS

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)


def main() -> int:
    """Parse the command line, run the sequences, and save the results.

    Returns:
        Exit status, 0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--hardware",
        action="store_true",
        help="Run on IBM hardware instead of the Aer simulator.",
    )
    parser.add_argument(
        "--backend",
        help=f"IBM device for --hardware (default: {HARDWARE_BACKEND}).",
    )
    parser.add_argument(
        "--qubit", type=int, default=0, help="Physical qubit on hardware."
    )
    parser.add_argument(
        "--lengths",
        type=int,
        nargs="+",
        default=list(LENGTHS),
        help="Sequence lengths.",
    )
    parser.add_argument(
        "--sequences", type=int, default=20, help="Random sequences per length."
    )
    parser.add_argument("--shots", type=int, default=1000, help="Shots per sequence.")
    parser.add_argument(
        "--seed",
        type=int,
        default=SEED,
        help=f"Seed of every random choice on the simulator (default: SEED = {SEED}).",
    )
    args = parser.parse_args()

    if args.backend is not None and not args.hardware:
        print(IGNORE_BACKEND)
    backend_name = (args.backend or HARDWARE_BACKEND) if args.hardware else None

    data = run(
        args.lengths,
        args.sequences,
        args.shots,
        backend_name,
        args.qubit if backend_name else None,
        args.seed,
    )

    RESULTS.mkdir(exist_ok=True)
    stem = f"rb_{data['backend']}"
    (RESULTS / f"{stem}.json").write_text(json.dumps(data, indent=2))
    analyze(data, RESULTS / f"{stem}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
