"""Entry point for the hydrogen molecule example.

    python hydrogen-molecule/main.py --distance=0.735 --hardware

Finds the ground-state energy of H2 with a variational quantum eigensolver
(VQE) for every combination of qubit mapping, the form of the Hamiltonian,
and ansatz, the trial circuit. It prints one table comparing them and saves
a figure with the convergence curves and the final errors.

Without --hardware the circuits run on the Aer simulator with exact energies
(set --shots for sampling noise). With --hardware they run on the IBM device
named by --backend (default ibm_rensselaer), with the default saved IBM
account, and every energy is sampled (4096 shots unless --shots is set).
Hardware runs every pair in turn, which takes many jobs. Select a few pairs
with --mappings and --ansatzes first.
"""

import argparse
import json
import sys
from pathlib import Path

from analysis import analyze
from encoding import ANSATZES
from execution import run
from ops import MAPPINGS

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)


def main() -> int:
    """Parse the command line, run every pair, and save the results.

    Returns:
        Exit status, 0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--distance",
        type=float,
        default=0.735,
        help="H-H bond length in angstrom (default: %(default)s, close to the equilibrium length).",
    )
    parser.add_argument(
        "--mappings",
        nargs="+",
        choices=MAPPINGS,
        default=list(MAPPINGS),
        help=f"Qubit mappings to run (default: all, {' '.join(MAPPINGS)}).",
    )
    parser.add_argument(
        "--ansatzes",
        nargs="+",
        choices=ANSATZES,
        default=list(ANSATZES),
        help=f"Ansatzes to run (default: all, {' '.join(ANSATZES)}).",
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
    parser.add_argument(
        "--reps", type=int, default=2, help="Layers of the HEA ansatzes (default: 2)."
    )
    parser.add_argument(
        "--starts",
        type=int,
        default=3,
        help="Random restarts of the optimizer (default: 3).",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=0,
        help=(
            "Sets the Estimator precision 1/sqrt(shots) of each energy. "
            "0 gives exact energies on the simulator (default: 0)."
        ),
    )
    parser.add_argument(
        "--maxiter",
        type=int,
        default=300,
        help="Largest number of COBYLA evaluations per start (default: 300).",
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

    if args.distance <= 0:
        parser.error("--distance must be positive")
    if backend_name is not None and args.shots == 0:
        args.shots = 4096  # hardware always samples

    data = run(
        args.distance,
        args.mappings,
        args.ansatzes,
        backend_name,
        args.reps,
        args.starts,
        args.shots,
        args.maxiter,
        seed=args.seed,
    )

    RESULTS.mkdir(exist_ok=True)
    # Write 0.735 as 0p735 so the file name has only one dot.
    stem = f"h2_{args.distance:g}A_{data['backend']}".replace(".", "p")
    (RESULTS / f"{stem}.json").write_text(json.dumps(data, indent=2))
    analyze(data, RESULTS / f"{stem}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
