# Unit 3: Applications

By the end of this unit you will be able to turn a problem about routes, protein chains, a nucleus, or a molecule into bits and Pauli operators. You will run the circuit on a simulator or on `ibm_rensselaer`, and compare the best result with a brute-force or exact answer. Each notebook follows the four-step recipe from [Unit 1](../01-Building-Blocks/README.md): encoding, operator, execution, analysis.

## Before you start

The notebooks assume these Unit 1 notebooks:

- [03 Encodings](../01-Building-Blocks/notebooks/03_Encodings.ipynb): binary, Gray, and one-hot codes, and penalties for invalid bitstrings.
- [08 Pauli sums](../01-Building-Blocks/notebooks/08_Pauli_Sums.ipynb): writing a cost function of bits as a sum of Pauli strings.
- [09 Sampler versus Estimator](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb): expectation values and standard error.
- [11 Fermions](../01-Building-Blocks/notebooks/11_Fermions.ipynb): needed for the hydrogen molecule only.

They also assume the variational loop from Unit 2: [VQE](../02-Assembling/notebooks/vqa.ipynb) for the deuteron and hydrogen notebooks, and [QAOA](../02-Assembling/notebooks/qaoa.ipynb) for the other two. Each notebook recaps its method in a few lines and links back to the Unit 2 notebook.

Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols): $\mathcal H$ is a Hamiltonian, $c_p$ is a fermion operator, and bitstrings put qubit 0 on the right. The folding and traveling-salesman notebooks list some bitstrings with qubit 0 first and say so where they do.

If any item is rusty, try three quick checks:

1. How many qubits store one of 5 choices in binary, and how many in one-hot form?
2. What is $(1-Z)/2$ on $\lvert 1\rangle$?
3. For any normalized state $\lvert\psi\rangle$ and Hamiltonian $\mathcal H$, how does $\langle\psi\vert\mathcal H\vert\psi\rangle$ compare with the ground-state energy $E_0$?

Answers: 3 qubits in binary and 5 in one-hot form. The value is 1, because $Z\lvert 1\rangle = -\lvert 1\rangle$. The expectation value is never below $E_0$ (the variational principle, defined in the Unit 2 VQE notebook).

## The notebooks

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 1 | [Traveling salesman](notebooks/traveling-salesman.ipynb) | write a tour as a table of bits, build a penalty Hamiltonian, and rank sampled tours | Unit 1: 03, 08, 09; Unit 2 QAOA |
| 2 | [Protein folding](notebooks/folding.ipynb) | compare unary, binary, and block-unary codes for a lattice fold by qubit count and term weight | Unit 1: 02, 03, 08, 09; Unit 2 QAOA |
| 3 | [Deuteron](notebooks/deuteron.ipynb) | compare qubit mappings and ansatzes by the energy error and circuit cost | Unit 2 VQE, Unit 1: 03, 08 |
| 4 | [Hydrogen molecule](notebooks/hydrogen-molecule.ipynb) | compare Hamiltonian forms and ansatzes, and scan the bond length | 3, Unit 1: 11 |

Notebook 1 and notebook 2 both recap QAOA and link to the Unit 2 notebook, so either can come first. Notebook 1 refers forward to notebook 2 as the problem where the encoding choice mattered most. Notebook 4 points back to notebook 3, and the deuteron Hamiltonian is a plain matrix with no fermion signs, so it is the easier start. Notebooks 3 and 4 each put the Operator step before the Encoding step and say why, which is the swapped order that Unit 1 describes.

## What the notebooks contain

Each notebook states the problem, then walks through the four steps with the code from its folder in `scripts/`. After each step comes a "Stop and think" passage with numbered observations. These passages state the answers. Each notebook ends with "Reading the results" and "What to try next". The try-next items have no written solutions. Some are open questions, so there is no answer key to check against. The notebooks have no Before-you-start section and no graded exercises.

## Running the notebooks

Open each notebook from `03-Applications/notebooks`. By default every notebook runs on the Aer simulator. The `USE_HARDWARE` switch in the Setup cell chooses simulator or hardware, as [Simulator or hardware](#simulator-or-hardware) describes. The deuteron and hydrogen notebooks use exact energies by default. Set `shots` to a number such as 4096 to add sampling noise.

## Running the scripts

Each notebook has a folder in `scripts/` with `main.py` and four modules: `encoding.py`, `ops.py`, `execution.py`, and `analysis.py`. Run `main.py` from the `scripts` folder:

```bash
cd 03-Applications/scripts
uv run python traveling-salesman/main.py traveling-salesman/example_cities.json
uv run python folding/main.py "HPPHHP" --encoding=binary
uv run python deuteron/main.py --states=8
uv run python hydrogen-molecule/main.py --distance=0.735
```

The circuits run on Aer unless you add `--hardware`. These flags are common to all four: `--hardware`, `--backend`, `--reps`, `--starts`, `--shots`, `--maxiter`, and `--seed`. Specific flags:

| Script | Extra flags |
|---|---|
| `traveling-salesman/main.py` | `--top` |
| `folding/main.py` | `--encoding`, `--grid`, `--top` |
| `deuteron/main.py` | `--states`, `--mappings`, `--ansatzes` |
| `hydrogen-molecule/main.py` | `--distance`, `--mappings`, `--ansatzes` |

Hardware runs of the deuteron and hydrogen scripts submit every pair in turn. Select a few pairs with `--mappings` and `--ansatzes` first.

## Simulator or hardware

Every notebook and every script runs on the Aer simulator by default. Each one has exactly one switch for a run on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `USE_HARDWARE = True` in the Setup cell. The default is `USE_HARDWARE = False`. `HARDWARE_BACKEND` names the device.
- Script: add `--hardware`. The option `--backend NAME` chooses the device and has an effect only together with `--hardware`. Without `--hardware`, the script prints one line that says it ignores `--backend`, and runs on the simulator.

With the switch on, the run uses the device instead of the simulator. It connects with your default saved IBM account, so you need a saved IBM token (see `00-Setup-Start-Here`). These notebooks and scripts have no option to choose another saved account, and they do not save job IDs for later retrieval, unlike the Unit 1 and Unit 2 scripts. The jobs of one optimization loop share one session. On hardware the deuteron and hydrogen runs always sample: `shots` becomes 4096 if it is 0.

Each notebook and each `main.py` also has one constant, `SEED = 1`. Every random choice on the simulator comes from it: the random starting angles, the shot noise, and the random choices of the transpiler. A second run therefore prints the same numbers. The script option `--seed` changes it. The folding and traveling-salesman runs draw everything from one generator. The deuteron and hydrogen runs use one generator for the shot noise, and they start a new generator from `SEED` for the starting angles of each (mapping, ansatz) pair, so that every pair gets the same starting angles. A run on hardware is never reproducible by seed, because the device adds its own noise.

## Where each term is defined

| Term | Notebook |
|---|---|
| tour, permutation matrix, QUBO, constraint penalty, Ising Hamiltonian | 1 |
| Quantum Approximate Optimization Algorithm (QAOA), cost layer, mixer | Unit 2 (`qaoa`); recapped in 1, 2 |
| HP lattice model, cardinality vector, unary, binary, and block-unary codes | 2 |
| invalid code, XY mixer | 2 |
| pionless effective field theory, harmonic-oscillator basis, truncation | 3 |
| qubit mapping, modeling error, computational error | 3 |
| ansatz, hardware-efficient ansatz, variational principle | Unit 2 (`vqa`); recapped in 3, 4 |
| minimal basis, spin orbital, Hartree-Fock, correlation energy | 4 |
| second quantization, chemical accuracy, Jordan-Wigner, parity, and Bravyi-Kitaev mappings | 4 |
| unitary coupled cluster (UCCD, UCCSD) | 4 |

More background on the folding encodings is in [`info/lattice-folding-encodings.md`](info/lattice-folding-encodings.md).
