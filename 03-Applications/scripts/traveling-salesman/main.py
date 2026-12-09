"""Entry point for the traveling salesman example.

    python traveling-salesman/main.py cities.json --hardware

The input is a JSON file with city names and a table of travel costs (see
example_cities.json). The script runs QAOA to find a cheap tour that visits
every city once and returns to the first city. It prints the sampled tours
ranked by cost and saves a figure with the best tour and the tour spectrum.

Without --hardware the circuit runs on the Aer simulator. With --hardware it
runs on the IBM device named by --backend (default ibm_rensselaer), with the
default saved IBM account. A problem with n
cities needs (n - 1)^2 qubits, so the simulator handles up to 5 cities.
"""

import argparse
import json
import sys
from pathlib import Path

from analysis import analyze
from encoding import n_qubits
from execution import run
from ops import load_problem

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)
MAX_SIM_QUBITS = 22


def main() -> int:
    """Parse the command line, run QAOA, and save the results.

    Returns:
        Exit status, 0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "cities", type=Path, help="JSON file with 'cities' and 'costs'."
    )
    parser.add_argument(
        "--hardware",
        action="store_true",
        help="Run on IBM hardware instead of the Aer simulator.",
    )
    parser.add_argument(
        "--backend",
        help=f"IBM device for --hardware (default: {HARDWARE_BACKEND}).",
    )
    parser.add_argument("--reps", type=int, default=2, help="QAOA layers (default: 2).")
    parser.add_argument(
        "--starts",
        type=int,
        default=3,
        help="Random restarts of the optimizer (default: 3).",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=4096,
        help=(
            "Sets the Estimator precision 1/sqrt(shots) in the optimizer loop, "
            "and the number of shots of the final Sampler run (default: 4096)."
        ),
    )
    parser.add_argument(
        "--maxiter",
        type=int,
        default=150,
        help="Largest number of COBYLA evaluations per start (default: 150).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=SEED,
        help=f"Seed of every random choice on the simulator (default: SEED = {SEED}).",
    )
    parser.add_argument(
        "--top", type=int, default=10, help="Tours to list (default: %(default)s)."
    )
    args = parser.parse_args()

    if args.backend is not None and not args.hardware:
        print(IGNORE_BACKEND)
    backend_name = (args.backend or HARDWARE_BACKEND) if args.hardware else None

    try:
        names, dist = load_problem(args.cities)
    except (OSError, KeyError, ValueError) as exc:
        parser.error(f"could not read {args.cities}: {exc}")

    qubits = n_qubits(len(names))
    print(f"{len(names)} cities ({', '.join(names)}) need {qubits} qubits")
    if backend_name is None and qubits > MAX_SIM_QUBITS:
        parser.error(
            f"{qubits} qubits is too many for the simulator. "
            "Use fewer cities or --hardware"
        )

    data = run(
        names,
        dist,
        backend_name,
        args.reps,
        args.starts,
        args.shots,
        args.maxiter,
        seed=args.seed,
    )

    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"{args.cities.stem}_{data['backend']}"
    stem.with_suffix(".json").write_text(json.dumps(data, indent=2))
    analyze(data, stem.with_suffix(".png"), args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main())
