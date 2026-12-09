#!/usr/bin/env python3
"""Grover's algorithm: search an unsorted list with fewer oracle calls.

The problem
-----------
There are N = 2^n possible items, and a black box (the "oracle") that can
tell us whether a given item is one of the M "marked" ones. Find a marked
item. With no structure to exploit, a classical search for one marked item
checks about N/2 items on average (about N/(M+1) for M marked items).
Grover's algorithm needs only about (pi/4) * sqrt(N/M) oracle calls, a
quadratic speedup.

How it works
------------
Start in an equal superposition of all N items (Hadamards). Then repeat a
two-step "Grover iteration":

1. Oracle: flip the sign (phase) of each marked state. The probabilities
   do not change yet, but the marked states now point the opposite way from
   the rest.
2. Diffuser: reflect every amplitude about the average amplitude. Because
   the marked states are below average after step 1, this boosts them.

Geometrically, each iteration rotates the state by an angle 2*theta toward
the marked states, where sin(theta) = sqrt(M/N). After k iterations,

    P(success) = sin^2((2k + 1) * theta).

This peaks near k = (pi / (4*theta)) - 1/2. Running *more* iterations rotates
past the target and the success probability falls again. Use --iterations to
see that rise and fall, for example ``--iterations 0 1 2 3``.

Circuit:  H^n, then k times [ oracle, diffuser ], then measure.

How the reflections are built
-----------------------------
Both steps need a gate that flips the sign of one specific basis state. We
build it from a multi-controlled Z: X gates turn the target pattern into all
ones, the multi-controlled Z flips the sign of the all-ones state, and the X
gates are then undone. The diffuser is this same gate for the state
|00...0>, sandwiched between Hadamard layers.

On hardware, the n = 3, k = 2 circuit is deep. Transpiled for a fake IBM
backend at optimization level 1, the level _common.py uses, it has about 45
two-qubit gates. So P(marked) will be noticeably lower than the ideal 0.945,
and k = 1 may do better than k = 2. The ideal curve ignores noise, so hardware
results show how errors accumulate with circuit depth.

Run with no arguments for n = 3 and marked state 0b110. Pass --hardware
to also run on IBM hardware.
"""

import math
import sys

import numpy as np
from _common import make_parser, run_experiments
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

SEED = 1  # default --seed: the same seed gives the same simulator counts


def _flip_phase_of(circuit: QuantumCircuit, qubits: list, state: int) -> None:
    """Multiply the amplitude of one basis state by -1, leaving others alone.

    Parameters
    ----------
    circuit : QuantumCircuit
        Circuit to add the gates to.
    qubits : list
        The qubits to act on. Qubit i is bit i of ``state``.
    state : int
        The basis state to flip, as an integer.
    """
    # X on every qubit where state has a 0, so the target becomes 11...1.
    zeros = [q for i, q in enumerate(qubits) if not (state >> i) & 1]
    if zeros:
        circuit.x(zeros)
    # Multi-controlled Z, written as H - multi-controlled X - H on the last qubit.
    circuit.h(qubits[-1])
    circuit.mcx(qubits[:-1], qubits[-1])
    circuit.h(qubits[-1])
    if zeros:
        circuit.x(zeros)


def build_oracle(n: int, marked: list[int]) -> QuantumCircuit:
    """Build a phase oracle that flips the sign of every marked state.

    A phase oracle multiplies |x> by (-1)^f(x), with f(x) = 1 for a marked x,
    and needs no ancilla.

    Parameters
    ----------
    n : int
        Number of qubits.
    marked : list[int]
        The marked items, as integers.

    Returns
    -------
    QuantumCircuit
        The oracle, acting on n qubits.
    """
    oracle = QuantumCircuit(n, name="oracle")
    for w in marked:
        _flip_phase_of(oracle, list(oracle.qubits), w)
    return oracle


def build_diffuser(n: int) -> QuantumCircuit:
    """Build the diffuser, which reflects amplitudes about their average.

    It flips the sign of |00...0> between two layers of Hadamards. That equals
    "inversion about the mean," up to a global phase that has no effect.

    Parameters
    ----------
    n : int
        Number of qubits.

    Returns
    -------
    QuantumCircuit
        The diffuser, acting on n qubits.
    """
    diffuser = QuantumCircuit(n, name="diffuser")
    diffuser.h(range(n))
    _flip_phase_of(diffuser, list(diffuser.qubits), 0)
    diffuser.h(range(n))
    return diffuser


def optimal_iterations(n: int, num_marked: int) -> int:
    """Return the number of iterations that maximizes the success probability.

    Parameters
    ----------
    n : int
        Number of qubits (N = 2^n items).
    num_marked : int
        Number of marked items, M.

    Returns
    -------
    int
        The best iteration count. It is 0 when more than half the items are
        marked, because one iteration cannot improve on the starting
        superposition, and a random guess already succeeds at least half the
        time.
    """
    theta = math.asin(math.sqrt(num_marked / 2**n))
    return max(0, round(math.pi / (4 * theta) - 0.5))


def build_grover_circuit(n: int, marked: list[int], num_iterations: int) -> QuantumCircuit:
    """Build the full Grover circuit.

    Parameters
    ----------
    n : int
        Number of qubits.
    marked : list[int]
        The marked items, as integers.
    num_iterations : int
        How many (oracle, diffuser) pairs to apply.

    Returns
    -------
    QuantumCircuit
        A circuit that measures all n qubits into register "meas".
    """
    qubits = QuantumRegister(n, name="q")
    bits = ClassicalRegister(n, name="meas")
    circuit = QuantumCircuit(qubits, bits, name=f"grover_k={num_iterations}")
    circuit.h(qubits)  # equal superposition of all items
    oracle, diffuser = build_oracle(n, marked), build_diffuser(n)
    for _ in range(num_iterations):
        circuit.barrier()
        circuit.compose(oracle, inplace=True)
        circuit.compose(diffuser, inplace=True)
    circuit.barrier()
    circuit.measure(qubits, bits)
    return circuit


def main() -> int:
    """Search for the marked state(s) on Aer, then on hardware."""
    parser = make_parser(
        "Grover search on Aer (add --hardware for IBM hardware).",
        seed=SEED,
    )
    parser.add_argument(
        "-n",
        "--qubits",
        type=int,
        default=3,
        help="Number of qubits. The search space has 2^n items (default: 3).",
    )
    parser.add_argument(
        "--marked",
        type=lambda s: int(s, 0),
        nargs="+",
        default=[0b110],
        help="Marked item(s), for example 0b110 (default: 0b110).",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        nargs="+",
        default=None,
        help="Iteration count(s) to run (default: the optimal count).",
    )
    args = parser.parse_args()
    rng = np.random.default_rng(args.seed)
    n = args.qubits
    if n < 2 or any(not 0 <= w < 2**n for w in args.marked):
        parser.error(f"need n >= 2 and --marked values that fit in {n} bits")
    marked = sorted(set(args.marked))
    marked_strings = {f"{w:0{n}b}" for w in marked}
    ks = args.iterations or [optimal_iterations(n, len(marked))]
    print(
        f"Grover, n={n} (N={2**n}), marked = {sorted(marked_strings)}, iterations = {ks}"
    )

    circuits = {f"k={k}": build_grover_circuit(n, marked, k) for k in ks}

    def report(prefix: str, name: str, counts: dict) -> None:
        total = sum(counts.values())
        p = sum(c for s, c in counts.items() if s in marked_strings) / total
        k = int(name.split("=")[1])
        theta = math.asin(math.sqrt(len(marked) / 2**n))
        ideal = math.sin((2 * k + 1) * theta) ** 2
        print(
            f"[{prefix}] {name:<5} P(marked) = {p:.3f} (ideal {ideal:.3f}, "
            f"random guess {len(marked) / 2**n:.3f})"
        )
        top = sorted(counts.items(), key=lambda kv: -kv[1])[:4]
        print(f"[{prefix}] top counts: {dict(top)}")

    return run_experiments(circuits, args, report, rng)


if __name__ == "__main__":
    sys.exit(main())
