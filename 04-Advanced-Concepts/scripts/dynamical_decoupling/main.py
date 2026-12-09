"""Entry point for the dynamical decoupling example.

    python dynamical_decoupling/main.py --hardware --qubit=0

Measures how long a qubit in |+> keeps its phase during an idle time, with no
pulses, with one pulse (the Hahn echo), and with XY4 pulses. Fits the decay
of each curve, prints the decay times, and sweeps the number of pulses at one
idle time to show that more pulses stop helping. It saves the data and two
figures.

Without --hardware the circuits run on the Aer simulator with the noise of
ops.py, so the fits can be checked against the noise model. --pulse-error sets
the error of each pulse there. With --hardware they run on the IBM device
named by --backend (default ibm_rensselaer), with the default saved IBM
account, and the device supplies the noise.
Add --runtime-dd to also run the service's own dynamical decoupling
(Estimator option dynamical_decoupling.enable, sequence types XpXm and XY4).
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from analysis import analyze, analyze_sweep
from execution import run, run_sweep
from ops import DEFAULT_T_MAX, PULSE_ERROR

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)


def main() -> int:
    """Parse the command line, run the experiments, and save the results.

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
    parser.add_argument("--points", type=int, default=41, help="Idle times per curve.")
    parser.add_argument(
        "--t-max",
        type=float,
        default=DEFAULT_T_MAX,
        help="Longest idle time in microseconds.",
    )
    parser.add_argument(
        "--precision",
        type=float,
        default=0.02,
        help="Target standard error of each expectation value.",
    )
    parser.add_argument(
        "--pulse-error",
        type=float,
        default=PULSE_ERROR,
        help="Depolarizing probability of one pulse (simulator only).",
    )
    parser.add_argument(
        "--runtime-dd",
        action="store_true",
        help="Hardware only: also run the runtime's dynamical decoupling.",
    )
    parser.add_argument(
        "--sweep-time",
        type=float,
        default=50.0,
        help="Idle time of the pulse-count sweep in microseconds.",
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

    # One generator for the whole run: the curves, then the sweep.
    rng = np.random.default_rng(args.seed)
    data = run(
        t_max=args.t_max,
        points=args.points,
        backend_name=backend_name,
        qubit=args.qubit,
        precision=args.precision,
        pulse_error=args.pulse_error,
        runtime_dd=args.runtime_dd,
        seed=args.seed,
        rng=rng,
    )
    sweep = run_sweep(
        total=args.sweep_time,
        backend_name=backend_name,
        qubit=args.qubit,
        precision=args.precision,
        seed=args.seed,
        rng=rng,
    )

    RESULTS.mkdir(exist_ok=True)
    stem = f"dd_{data['backend']}"
    saved = {"curves": data, "sweep": sweep}
    (RESULTS / f"{stem}.json").write_text(json.dumps(saved, indent=2))
    analyze(data, RESULTS / f"{stem}.png")
    print()
    analyze_sweep(sweep, RESULTS / f"{stem}_sweep.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
