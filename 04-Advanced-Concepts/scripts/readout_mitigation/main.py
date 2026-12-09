"""Entry point for the readout mitigation example.

    python readout_mitigation/main.py --hardware --qubit=0

Measures the readout error of a qubit with two calibration circuits, sweeps
the state RY(theta)|0> so that the true <Z> runs from +1 to -1, and corrects
the measured <Z> in two ways: by inverting the confusion matrix, and by
twirling the measurement (a random bit flip before the measurement, undone in
the counts) followed by a rescaling. Prints the readout error and the bias
of each method, and saves the data and a figure.

Without --hardware the circuits run on the Aer simulator with the readout
error of ops.py, so the corrections can be checked against the truth. With
--hardware they run on the IBM device named by --backend (default
ibm_rensselaer), with the default saved IBM account. On the device the
Estimator with IBM's measurement twirling and mitigation runs as
well, and its result is added to the table.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from analysis import analyze
from execution import run

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)


def main() -> int:
    """Parse the command line, run the circuits, and save the results.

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
        "--points", type=int, default=13, help="RY angles in the sweep."
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=4000,
        help="Shots per angle (default 4000). On hardware the extra Estimator job "
        "uses the precision 1/sqrt(shots).",
    )
    parser.add_argument(
        "--randomizations",
        type=int,
        default=20,
        help="Randomizations R per twirled run.",
    )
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
        args.points,
        args.shots,
        args.randomizations,
        backend_name,
        args.qubit if backend_name else None,
        rng=np.random.default_rng(args.seed),
    )

    RESULTS.mkdir(exist_ok=True)
    stem = f"readout_{data['backend']}"
    (RESULTS / f"{stem}.json").write_text(json.dumps(data, indent=2))
    analyze(data, RESULTS / f"{stem}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
