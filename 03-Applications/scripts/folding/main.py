"""Entry point for the lattice protein folding example.

    python folding/main.py "HPPHHP" --encoding=binary --hardware

Runs QAOA on the HP lattice model for the given sequence of H (hydrophobic)
and P (polar) beads. It prints the sampled conformations ranked by energy and
saves a figure with the best conformation and the energy spectrum.

Without --hardware the circuit runs on the Aer simulator. With --hardware it
runs on the IBM device named by --backend (default ibm_rensselaer), with the
default saved IBM account. The grid defaults to the most nearly square grid
that fits the chain (for example 2x3 for 6 beads and 3x3 for 7 beads). The
number of qubits depends on the encoding, and the script prints it before
running.
"""

import argparse
import json
import sys
from pathlib import Path

from analysis import analyze
from encoding import ENCODINGS, coordinate_cardinality, n_qubits
from execution import run
from ops import auto_grid

RESULTS = Path(__file__).parent / "results"
SEED = 1
HARDWARE_BACKEND = "ibm_rensselaer"
IGNORE_BACKEND = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."  # noqa: E501
)
MAX_SIM_QUBITS = 22


def parse_grid(text: str) -> tuple[int, int]:
    """Turn a command-line grid size such as "2x3" into (2, 3).

    Args:
        text: Grid size as rows x columns.

    Returns:
        The grid size.
    """
    a, b = text.lower().split("x")
    return int(a), int(b)


def main() -> int:
    """Parse the command line, run QAOA, and save the results.

    Returns:
        Exit status, 0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "sequence", help='Chain of H and P beads, for example "HPPHHP".'
    )
    parser.add_argument(
        "--encoding",
        choices=ENCODINGS,
        default="binary",
        help="How a fold becomes bits (default: %(default)s).",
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
        "--grid",
        type=parse_grid,
        help=(
            "Lattice size such as 2x3 (default: automatic). Bead 0 always "
            "sits on an even site. On a grid with an odd number of sites, "
            "such as 3x3, the best fold can be out of reach."
        ),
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
        "--top",
        type=int,
        default=10,
        help="Conformations to list (default: %(default)s).",
    )
    args = parser.parse_args()

    if args.backend is not None and not args.hardware:
        print(IGNORE_BACKEND)
    backend_name = (args.backend or HARDWARE_BACKEND) if args.hardware else None

    sequence = args.sequence.upper()
    if len(sequence) < 4 or set(sequence) - {"H", "P"}:
        parser.error("sequence must be at least 4 beads, using only H and P")
    grid = args.grid or auto_grid(len(sequence))
    if grid[0] * grid[1] < len(sequence):
        parser.error(f"a {grid[0]}x{grid[1]} grid has fewer sites than beads")

    qubits = n_qubits(
        coordinate_cardinality(len(sequence), grid), args.encoding
    )
    print(
        f"{sequence}: {len(sequence)} beads on a {grid[0]}x{grid[1]} grid, "
        f"{args.encoding} encoding needs {qubits} qubits"
    )
    if backend_name is None and qubits > MAX_SIM_QUBITS:
        parser.error(
            f"{qubits} qubits is too many for the simulator. Use a denser "
            "encoding, a smaller grid, or --hardware"
        )

    data = run(
        sequence,
        grid,
        args.encoding,
        backend_name,
        args.reps,
        args.starts,
        args.shots,
        args.maxiter,
        seed=args.seed,
    )

    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"{sequence}_{args.encoding}_{data['backend']}"
    stem.with_suffix(".json").write_text(json.dumps(data, indent=2))
    analyze(data, stem.with_suffix(".png"), args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main())
