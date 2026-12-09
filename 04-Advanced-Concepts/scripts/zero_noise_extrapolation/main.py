"""Entry point for the zero-noise extrapolation example.

    python zero_noise_extrapolation/main.py --hardware --qubits 0 1

Runs a two-qubit circuit whose ideal <ZZ> is known, at several noise factors,
extrapolates to zero noise with three models, and prints one table that
compares the unmitigated value, the mitigated values, and the ideal value. It
saves the data and a figure with the data, the fits, and the ideal value.

Without --hardware the circuit runs on the Aer simulator with a depolarizing
error on every CX gate (ops.SIM_CX_ERROR). The measurement is repeated
--repeats times, so the table shows the spread of each estimate as well as its
mean. With --hardware it runs on the IBM device named by --backend (default
ibm_rensselaer), with the default saved IBM account. There the IBM Runtime
Estimator folds the gates and extrapolates
(options.resilience.zne_mitigation), the measurement runs once, and the table
shows that one result. The hardware path has not been tested.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from analysis import analyze
from execution import run
from ops import FACTORS, N_CX

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)


def main() -> int:
    """Parse the command line, run the measurement, and save the results.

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
        "--qubits",
        type=int,
        nargs=2,
        default=[0, 1],
        help="Two connected physical qubits on hardware.",
    )
    parser.add_argument(
        "--n-cx", type=int, default=N_CX, help="CX gates in the circuit (even)."
    )
    parser.add_argument(
        "--factors", type=float, nargs="+", default=list(FACTORS), help="Noise factors."
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=200,
        help="Repeats of the measurement (simulator).",
    )
    parser.add_argument(
        "--precision",
        type=float,
        default=0.02,
        help="Target standard error of each expectation value.",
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
        (args.n_cx,),
        args.factors,
        args.repeats,
        args.precision,
        backend_name,
        args.qubits,
        rng=np.random.default_rng(args.seed),
    )

    RESULTS.mkdir(exist_ok=True)
    stem = f"zne_{data['backend']}"
    (RESULTS / f"{stem}.json").write_text(json.dumps(data, indent=2))
    analyze(data, RESULTS / f"{stem}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
