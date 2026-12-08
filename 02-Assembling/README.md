# Unit 2: Assembling algorithms

By the end of this unit you will be able to take a hidden bitstring, a marked item, or a lowest-energy problem and solve it with a short circuit. You will run the circuit on a simulator or on `ibm_rensselaer`, and explain why the measured counts match theory. Each notebook combines pieces from Unit 1: oracles, phase, interference, rotations, and expectation values. Unit 3 applies these algorithms to molecules, nuclei, and optimization problems.

## Before you start

The notebooks assume the Unit 1 notebooks listed in the table below, plus eigenvalues and eigenvectors from linear algebra. Every notebook also assumes that you read bitstrings with qubit 0 on the right, as in [Unit 1, Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb). Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols).

If any item is rusty, try three quick checks:

1. A control qubit starts in $\lvert +\rangle$ and receives a phase $e^{i\pi}$ on its $\lvert 1\rangle$ part. After a Hadamard gate, what is the probability of measuring 1?
2. What state does a Hadamard gate make from $\lvert -\rangle$?
3. In the Qiskit bitstring `110`, which qubits hold a 1?

Answers: 1, because the phase turns $\lvert +\rangle$ into $\lvert -\rangle$ and the Hadamard gate turns that into $\lvert 1\rangle$. Then $\lvert 1\rangle$. Then qubits 1 and 2.

## The notebooks

The folder lists the notebooks alphabetically. The order below follows the dependencies that the notebooks state.

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 1 | [Phase kickback](notebooks/phase_kickback.ipynb) | predict the measured probability when a controlled gate puts a phase on its control qubit | Unit 1: 02, 04, 06 |
| 2 | [Deutsch-Jozsa](notebooks/deutsch_jozsa.ipynb) | decide whether a hidden function is constant or balanced with one oracle call | 1, Unit 1: 02 |
| 3 | [Bernstein-Vazirani](notebooks/bernstein_vazirani.ipynb) | recover a hidden bitstring with one oracle call | 2 |
| 4 | [Simon](notebooks/simon.ipynb) | find a hidden XOR mask from random measured strings | 2, 3, Unit 1: 02, 06 |
| 5 | [Grover](notebooks/grover.ipynb) | choose the number of search iterations and predict the success probability | 1, Unit 1: 02, 04 |
| 6 | [Phase estimation](notebooks/phase_estimation.ipynb) | read an eigenvalue phase as a binary fraction from counting qubits | 1, Unit 1: 04, 07 |
| 7 | [VQE](notebooks/vqa.ipynb) | minimize an energy over circuit angles and compare two ansatzes | Unit 1: 07 to 10 |
| 8 | [QAOA](notebooks/qaoa.ipynb) | encode Max-Cut as a cost Hamiltonian and sample candidate cuts | 7, Unit 1: 07 to 09 |

Notebook 1 states that it is the engine behind notebooks 2, 3 and 6, and the usual way to build the phase oracle for notebook 5. Notebook 3 uses the same circuit as notebook 2. Notebook 8 compares itself with notebook 7. Notebooks 4 and 5 do not cite each other.

Notebooks 1 to 6 read counts from the Sampler. Notebooks 7 and 8 use the Estimator, as in [Unit 1, Notebook 09](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb).

## What the notebooks contain

Each notebook states the problem, explains the method, and builds the circuit in numbered steps. Each ends with a run cell that compares the counts with theory. Each opens with a one-line list of the Unit 1 notebooks it builds on, and the Hadamard-transform, QFT, Grover-reflection, and Simon partial-measurement derivations sit before the steps that use them. None has graded exercises, and only the Deutsch-Jozsa notebook gives written answers to its questions.

Notebooks 2, 3, 4, 6, 7 and 8 end with suggestions to change a setting and rerun, such as a new hidden string. Notebooks 7 and 8 list five and six. Only the questions in notebook 2 have written answers.

## Running the notebooks

Open each notebook from `02-Assembling/notebooks`. By default every notebook runs only on the Aer simulator. To also run on `ibm_rensselaer`, set `use_hardware=True` in the settings cell near the top. You need a saved IBM token (see `00-Setup-Start-Here`).

## Running the scripts

Each notebook has a script with the same name in `scripts/`. All scripts share the helper file `_common.py`. Run them from the `scripts` folder:

```bash
cd 02-Assembling/scripts
uv run python grover.py
uv run python grover.py --qubits 4 --marked 5
uv run python grover.py --hardware
uv run python grover.py --help
```

Like the Unit 1 scripts, the first six scripts run only on Aer by default. Pass `--hardware` to also run on hardware. The two variational scripts, `vqa.py` and `qaoa.py`, also run on Aer by default. With `--hardware` they run on hardware instead of Aer, and `--mode job`, `--mode session` (the default), or (for `vqa.py` only) `--mode batch` chooses how the hardware jobs are grouped.

Every script accepts `--shots`, `--seed`, `--backend`, `--name` (saved account name), and `--hardware`. Without `--hardware`, `--backend` is ignored and the script says so. The first six scripts also accept `--poll-interval`. In `vqa.py`, `--shots` only sets the Estimator precision $1/\sqrt{\text{shots}}$ (it is not a shot count). In `qaoa.py`, it sets that precision for the optimizer loop and is a real shot count for the final sampling step. These flags are specific to each script:

| Script | Extra flags |
|---|---|
| `deutsch_jozsa.py` | `--qubits`, `--oracle`, `--mask`, `--flip` |
| `bernstein_vazirani.py`, `simon.py` | `--qubits`, `--secret` |
| `grover.py` | `--qubits`, `--marked`, `--iterations` |
| `phase_estimation.py` | `--counting`, `--theta` |
| `phase_kickback.py` | `--phases` |
| `vqa.py` | `--hamiltonian`, `--qubits`, `--mode`, `--maxiter`, `--starts`, `--outdir`, `--plot`, `--show` |
| `qaoa.py` | `--graph`, `--mode`, `--maxiter`, `--starts`, `--outdir`, `--plot`, `--show` |

Without `uv`, use plain `python` (Option C of the root README).

## Where each term is defined

Unit 1 terms keep their Unit 1 definitions.

| Term | Notebook |
|---|---|
| phase kickback, controlled-phase gate | 1 |
| $n$-qubit Hadamard transform, dot product mod 2 | 2 |
| constant function, balanced function | 2 |
| 2-to-1 function, collision, Gaussian elimination over GF(2) | 4 |
| marked item, Grover iteration, diffuser, iteration count, reflection | 5 |
| counting qubit, quantum Fourier transform (QFT) and its inverse, binary fraction | 6 |
| variational principle, ansatz, Variational Quantum Eigensolver (VQE) | 7 |
| product ansatz, hardware-efficient ansatz, expressibility | 7 |
| Heisenberg model, singlet, antiferromagnet | 7 |
| job, session, and batch execution modes | 7 |
| Max-Cut, cost Hamiltonian, mixer, approximation ratio | 8 |
| Quantum Approximate Optimization Algorithm (QAOA) | 8 |
