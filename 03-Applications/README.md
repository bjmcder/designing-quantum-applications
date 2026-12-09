# Unit 3: Applications

By the end of this unit you will be able to turn a problem about routes, protein chains, a nucleus, or a molecule into bits and Pauli operators. You will run the circuit on a simulator or on `ibm_rensselaer`, and compare the best result with a brute-force or exact answer. Each notebook follows the four-step recipe from [Unit 1](../01-Building-Blocks/README.md): encoding, operator, execution, analysis.

## Before you start

The notebooks assume these Unit 1 notebooks:

- [01 One-bit operators](../01-Building-Blocks/notebooks/01_One_Bit_Operators.ipynb): the number operator $(I-Z)/2$, which reads the value of a bit. Needed for the traveling salesman and folding notebooks.
- [03 Encodings](../01-Building-Blocks/notebooks/03_Encodings.ipynb): binary, Gray, and one-hot codes, and penalties for invalid bitstrings.
- [07 Rotations](../01-Building-Blocks/notebooks/07_Rotations.ipynb): a rotation built from a Pauli string. Needed for all four notebooks: the $R_{zz}$ gate in the traveling salesman notebook, the CX ladder of a $Z$-string rotation in the folding notebook, and `PauliEvolutionGate` in the deuteron and hydrogen notebooks.
- [08 Pauli sums](../01-Building-Blocks/notebooks/08_Pauli_Sums.ipynb): writing a cost function of bits as a sum of Pauli strings, and the hopping operator of Example 3, which the folding notebook uses.
- [09 Sampler versus Estimator](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb): expectation values and standard error.
- [11 Fermions](../01-Building-Blocks/notebooks/11_Fermions.ipynb): needed for the hydrogen molecule only.

They also assume the variational loop from Unit 2: [VQE](../02-Assembling/notebooks/vqa.ipynb) for the deuteron and hydrogen notebooks, and [QAOA](../02-Assembling/notebooks/qaoa.ipynb) for the other two. Each notebook recaps its method in a few lines and links back to the Unit 2 notebook.

Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols): $\mathcal H$ is a Hamiltonian, $c_p$ is a fermion operator, and bitstrings put qubit 0 on the right. The folding and traveling-salesman notebooks print some bitstrings qubit 0 first, with qubit 0 on the left, and say so where they do. The terms and symbols that this unit adds are in the [Glossary of terms](#glossary-of-terms) and the [Glossary of symbols](#glossary-of-symbols) at the end of this README.

If any item is rusty, try three quick checks:

1. How many qubits store one of 5 choices in binary, and how many in one-hot form?
2. What is $(I-Z)/2$ on $\lvert 1\rangle$?
3. For any normalized state $\lvert\psi\rangle$ and Hamiltonian $\mathcal H$, how does $\langle\psi\vert\mathcal H\vert\psi\rangle$ compare with the ground-state energy $E_0$?

Answers: 3 qubits in binary and 5 in one-hot form. The value is 1, because $Z\lvert 1\rangle = -\lvert 1\rangle$. The expectation value is never below $E_0$ (the variational principle, defined in the Unit 2 VQE notebook).

## The notebooks

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 1 | [Traveling salesman](notebooks/traveling-salesman.ipynb) | write a route through all the cities as a table of bits, build a Hamiltonian that penalizes tables that are not routes, and rank the sampled routes by cost | Unit 1: 01, 03, 07, 08, 09; Unit 2 QAOA |
| 2 | [Protein folding](notebooks/folding.ipynb) | compare one-hot, binary, and block-unary codes for the grid positions of a chain, by the number of qubits and by the number of qubits that the largest Pauli term acts on | Unit 1: 01, 03, 07, 08, 09; Unit 2 QAOA |
| 3 | [Deuteron](notebooks/deuteron.ipynb) | compare ways to store the basis states in qubits, and ansatzes, by how far the energy found misses the exact energy and by how many gates the circuit needs | Unit 1: 03, 07, 08, 09; Unit 2 VQE |
| 4 | [Hydrogen molecule](notebooks/hydrogen-molecule.ipynb) | compare ways to write the Hamiltonian of the molecule on qubits, and ansatzes, by how far the energy found misses the exact energy, and find the distance between the atoms that gives the lowest energy | Unit 1: 07, 08, 09, 11; Unit 2 VQE; this unit's notebook 3 |

Notebook 1 and notebook 2 both recap QAOA and link to the Unit 2 notebook, so either can come first. Notebook 2 refers back to notebook 1 in places, but does not require it. Notebook 1 refers forward to notebook 2 as the problem where the encoding choice mattered most. Notebook 4 points back to notebook 3, and the deuteron Hamiltonian is a plain matrix with no fermion signs, so it is the easier start. Notebooks 3 and 4 each put the Operator step before the Encoding step and say why, which is the swapped order that Unit 1 describes.

## What the notebooks contain

Each notebook opens with a "Before you start" passage: the prerequisites with links, three quick questions with answers, and the things that you can do after the notebook. Then it states the problem and walks through the four steps with the code from its folder in `scripts/`. After each step comes a "Stop and think" passage with numbered observations. These passages state the answers. Some of them end with a "Try it" prompt.

Each notebook ends with five parts:

- "Reading the results", which explains the figures of the last step.
- "What to try next", a list of suggestions.
- "Answers to the things to try", written answers to the "Try it" prompts and the suggestions. Some suggestions need hardware or a choice of your own, and their answers say what to look for.
- "What you can now do", which repeats the objectives in more detail.
- "Terms introduced in this notebook", a table that the [Glossary of terms](#glossary-of-terms) collects.

The notebooks have no graded exercises. More background on the folding encodings is in [`info/lattice-folding-encodings.md`](info/lattice-folding-encodings.md).

## Running the notebooks

Finish the setup in [00-Setup-Start-Here](../00-Setup-Start-Here/README.md) first. Then start Jupyter from the repository root with `uv run jupyter lab`, as in step 7 of [Option A of the root README](../README.md#option-a-local-installation-with-uv). That way the kernel, the Python process that runs a notebook's code (see the [Setup glossary](../00-Setup-Start-Here/README.md#glossary-of-terms)), uses the course environment. In VS Code, select the Python of the `.venv` folder in the repository root as the kernel.

Open each notebook from `03-Applications/notebooks`. By default every notebook runs on the Aer simulator. The `USE_HARDWARE` switch in the Setup cell chooses simulator or hardware, as [Simulator or hardware](#simulator-or-hardware) describes. The deuteron and hydrogen notebooks use exact energies by default. Set `shots` to a number such as 4096 to add shot noise.

In every notebook and script of this unit, `shots` sets the Estimator precision $1/\sqrt{\text{shots}}$ in the optimizer loop. The precision is the target standard error of each energy ([Unit 1, Notebook 09](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb)). Only the final sampling of the traveling salesman and folding runs uses `shots` as a number of shots.

## Running the scripts

Each notebook has a folder in `scripts/` with `main.py` and four modules: `encoding.py`, `ops.py`, `execution.py`, and `analysis.py`. Start in the repository root, the folder that holds `03-Applications`, and run `main.py` from the `scripts` folder:

```bash
cd 03-Applications/scripts
uv run python traveling-salesman/main.py traveling-salesman/example_cities.json
uv run python folding/main.py "HPPHHP" --encoding=binary
uv run python deuteron/main.py --states=8
uv run python hydrogen-molecule/main.py --distance=0.735
```

The `uv run` prefix runs the script in the pinned environment of the project, as [Option A of the root README](../README.md#option-a-local-installation-with-uv) explains. If you use [Option C of the root README](../README.md#option-c-bring-your-own-environment), your own Python setup, write `python` without `uv run`. The notebooks write the commands in that short form.

The circuits run on Aer unless you add `--hardware`. These flags are common to all four scripts, and `--help` prints them with their defaults:

| Flag | Meaning |
|---|---|
| `--hardware` | run on the IBM device instead of the Aer simulator |
| `--backend NAME` | the device for `--hardware` |
| `--reps` | the number of layers of the ansatz: QAOA layers, or layers of the hardware-efficient ansatzes |
| `--starts` | the number of random starting points of the optimizer |
| `--shots` | the Estimator precision $1/\sqrt{\text{shots}}$ in the optimizer loop, and the number of shots of the final sampling (traveling salesman and folding) |
| `--maxiter` | the largest number of COBYLA evaluations for each starting point |
| `--seed` | the seed of every random choice on the simulator |

Specific flags:

| Script | Extra flags |
|---|---|
| `traveling-salesman/main.py` | `--top` (how many tours to list) |
| `folding/main.py` | `--encoding` (`unary`, `binary`, or `bu`), `--grid` (the grid size), `--top` (how many folds to list) |
| `deuteron/main.py` | `--states` (the number of oscillator states $N$), `--mappings`, `--ansatzes` (the pairs to run) |
| `hydrogen-molecule/main.py` | `--distance` (the bond length in Å), `--mappings`, `--ansatzes` (the pairs to run) |

Hardware runs of the deuteron and hydrogen scripts submit every pair in turn. Select a few pairs with `--mappings` and `--ansatzes` first.

## Simulator or hardware

Every notebook and every script runs on the Aer simulator by default. Each one has exactly one switch for a run on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `USE_HARDWARE = True` in the Setup cell. The default is `USE_HARDWARE = False`. `HARDWARE_BACKEND` names the device.
- Script: add `--hardware`. The option `--backend NAME` chooses the device and has an effect only together with `--hardware`. Without `--hardware`, the script prints one line that says it ignores `--backend`, and runs on the simulator.

With the switch on, the run uses the device instead of the simulator. It connects with your default saved IBM account, so you need a saved IBM token. The script `02_save_token.py` in [`00-Setup-Start-Here`](../00-Setup-Start-Here/README.md) saves it. These notebooks and scripts have no option to choose another saved account, and they do not save job IDs for later retrieval, unlike Unit 1 and the six Sampler notebooks and scripts of Unit 2. The jobs of one optimization loop share one session. On hardware the deuteron and hydrogen runs always sample: `shots` becomes 4096 if it is 0.

Each notebook and each `main.py` also has one constant, `SEED = 1`. With the same seed, a second run on the simulator prints the same numbers. For this, the notebooks and scripts run the Aer simulator on one thread. On several threads, the numbers of a circuit with 14 or more qubits can change from run to run. The script option `--seed` changes the seed. A run on hardware is never reproducible by seed, because the device adds its own noise.

The seed fixes every random choice on the simulator: the random starting angles, the shot noise, and the choices that the transpiler makes when it rewrites a circuit for the backend. The folding and traveling-salesman runs draw everything from one generator. The deuteron and hydrogen runs use one generator for the shot noise. For the starting angles of each (mapping, ansatz) pair they start a new generator from `SEED`, so every pair gets the same starting angles. The basis scan of the deuteron notebook and the bond-length scan of the hydrogen notebook also start a new generator from `SEED`.

## Glossary of terms

Each notebook ends with its own table, "Terms introduced in this notebook". This glossary collects those tables in alphabetical order, and the First use column links the notebook that defines each term. Terms from Units 1 and 2 keep their definitions in the [Unit 1 Glossary of terms](../01-Building-Blocks/README.md#glossary-of-terms) and the [Unit 2 Glossary of terms](../02-Assembling/README.md#glossary-of-terms). Examples are QAOA, ansatz, hardware-efficient ansatz, depth, shot noise, variational principle, and the Jordan-Wigner transformation.

| Term | Definition | First use |
|---|---|---|
| antibonding orbital | the high-energy combination $\sigma_u$ of the two atomic orbitals, which is zero halfway between the nuclei | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| anti-Hermitian | said of a matrix $G$ with $G^\dagger=-G$. Then $iG$ is Hermitian and $e^{\theta G}$ is unitary | [deuteron](notebooks/deuteron.ipynb) |
| binding energy | the energy that must be added to pull a bound system apart into its free parts | [deuteron](notebooks/deuteron.ipynb) |
| block-unary binary (BU) | a code that splits the choices into groups of $g$ and gives each group a block of bits in binary, where exactly one block is nonzero | [folding](notebooks/folding.ipynb) |
| bonding orbital | the low-energy combination $\sigma_g$ of the two atomic orbitals, which puts the electrons between the nuclei | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| Bravyi-Kitaev mapping | the qubit mapping in which each qubit stores the parity of a block of orbitals, a balance between Jordan-Wigner and parity | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| cardinality vector | the list $(c_0,\ldots,c_{N-1})$ of how many choices each of the $N$ beads has, with the beads numbered from 0 | [folding](notebooks/folding.ipynb) |
| chemical accuracy | an energy error of at most 1.6 mHa, the precision needed to predict the energies of chemical reactions | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| combinatorial optimization | the search for the best of a finite but very large set of discrete choices, such as the orders in which to visit cities | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| computational error | the part of the error of an answer that comes from the circuit and the optimizer not finding the lowest energy of the model | [deuteron](notebooks/deuteron.ipynb) |
| correlation energy | the exact ground-state energy minus the Hartree-Fock energy | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| double excitation | the move of both electrons from $\sigma_g$ to $\sigma_u$, the operator $T = c^\dagger_1 c^\dagger_3 c_2 c_0$ | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| doubly degenerate | said of an energy level that two different states share | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| energy spectrum | a bar chart of the probability of sampling a fold at each energy, with one bar for invalid samples | [folding](notebooks/folding.ipynb) |
| error | in the deuteron and hydrogen notebooks, the energy that VQE found minus the exact energy of the same Hamiltonian | [deuteron](notebooks/deuteron.ipynb) |
| fitting | tuning a model parameter so that the model reproduces one measurement, then using the model to predict others | [deuteron](notebooks/deuteron.ipynb) |
| harmonic oscillator | a particle held by a force that grows in proportion to its distance from a center, like a spring. Its energy levels are equally spaced, $\hbar\omega$ apart | [deuteron](notebooks/deuteron.ipynb) |
| Hartree-Fock (HF) | the state with both electrons in the lowest orbital $\sigma_g$, one with spin up and one with spin down: the best single occupation pattern if the electrons ignored each other's motion | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| HP lattice model | a protein model in which each bead is H (hydrophobic) or P (polar), the chain sits on a grid with one bead per site, and each pair of H beads that touch without being chain neighbors lowers the energy by 1 | [folding](notebooks/folding.ipynb) |
| invalid code | a bit pattern that encodes no choice, for example `101` in binary when $c=5$ | [folding](notebooks/folding.ipynb) |
| Ising Hamiltonian | a Hamiltonian that is a sum of Pauli-$Z$ operators, products of them, and a constant. It is diagonal, so every bitstring is an eigenstate | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| minimal basis | the smallest set of orbitals for a molecule. For $\mathrm{H_2}$ it is one $1s$ orbital per atom (the STO-3G basis) | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| modeling error | the part of the error of an answer that comes from the model Hamiltonian not being exactly the real system | [deuteron](notebooks/deuteron.ipynb) |
| parity mapping | the qubit mapping in which qubit $k$ stores the parity $x_0+\dots+x_k \bmod 2$ of the occupations up to orbital $k$ | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| pionless effective field theory | the description of the nuclear force at low energy as a contact force, felt only when the two particles are on top of each other | [deuteron](notebooks/deuteron.ipynb) |
| qubit 0 first | the order of a printed bitstring in which qubit 0 is the leftmost character, the reverse of the order of Qiskit's count keys | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| qubit mapping | an encoding (Unit 1, Notebook 03) of the basis states of a problem: the rule that says which qubit basis state stands for which basis state of the problem. It changes the Pauli strings of the Hamiltonian, not its eigenvalues | [deuteron](notebooks/deuteron.ipynb) |
| QUBO | quadratic unconstrained binary optimization: a cost that is a quadratic function of bits, $x^TQx$ plus a constant, with no side conditions on the bits. Every rule is written into the cost as a penalty | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| reduced Hamiltonian | the 2-qubit Hamiltonian left after the two parity-mapping qubits that never change are removed | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| S wave | a state of relative motion with no angular momentum, in which the two particles do not rotate about each other | [deuteron](notebooks/deuteron.ipynb) |
| second quantization | writing a state of the electrons by listing which spin orbitals are occupied, and the Hamiltonian with the operators $c^\dagger_p$ and $c_p$ that fill and empty them | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| single excitation | the move of one electron from $\sigma_g$ to $\sigma_u$ with its spin kept, $c^\dagger_1 c_0$ or $c^\dagger_3 c_2$ | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| spherical coordinates | angles that describe a unit vector. A real vector with $N$ components needs $N-1$ of them, as in $c_0=\cos\theta_0$, $c_1=\sin\theta_0\cos\theta_1$ | [deuteron](notebooks/deuteron.ipynb) |
| spin orbital | an orbital together with one spin direction, up or down. It holds at most one electron | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| tour | a route that visits every city exactly once and returns to the first city | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| tour spectrum | a bar chart of the probability with which the circuit sampled each possible tour, cheapest first, with one bar for invalid samples | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| tridiagonal matrix | a matrix whose only nonzero entries are on the main diagonal and the two diagonals next to it | [deuteron](notebooks/deuteron.ipynb) |
| truncation | keeping only the first $N$ basis states, which turns the problem into an $N\times N$ matrix | [deuteron](notebooks/deuteron.ipynb) |
| unitary coupled cluster (UCC) | a family of chemistry ansatzes, each a product of exponentials $e^{\theta_k(\tau_k-\tau_k^\dagger)}$, one for each excitation operator $\tau_k$. UCCD uses the double excitation, and UCCSD adds the two single excitations | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| wave function | the list of amplitudes of a state in a basis. In the deuteron notebook the basis is the oscillator states $\lvert n\rangle$ | [deuteron](notebooks/deuteron.ipynb) |
| weight of a Pauli term | the number of qubits on which a Pauli term acts with $X$, $Y$, or $Z$ (not $I$). A term of weight $k$ is also called a $k$-body term | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| XY mixer | a QAOA mixer made of hopping operators $\tfrac12(XX+YY)$ (Unit 1, Notebook 08) between qubits of the same bead. It moves a 1 between qubits and keeps the number of 1s | [folding](notebooks/folding.ipynb) |

## Glossary of symbols

This table lists the symbols that this unit adds to the [Unit 1 Glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols) and the [Unit 2 Glossary of symbols](../02-Assembling/README.md#glossary-of-symbols). Symbols that keep their meaning from those tables, such as $c_p$ (a fermion operator) and $E_0$ (the ground-state energy), are not repeated. Energies are in MeV in the deuteron notebook and in hartree (Ha) in the hydrogen notebook. In the traveling salesman and folding notebooks, energies are pure numbers. The rows are in the order Latin letters, Greek letters, and then operators and brackets. A Units entry of 1 means a pure number with no units, and n/a means an operator, a state, a set, or a label. An operator gets n/a even when its matrix entries are energies.

Watch for these letters, which change meaning between notebooks:

- $c$: a city in the traveling salesman notebook, the number of choices of a bead in the folding notebook, and an amplitude ($c_0$, $c_1$, and so on) in the deuteron notebook. In the hydrogen notebook, $c_p$ is the fermion operator of Unit 1. In the shot-noise formula of the deuteron and hydrogen notebooks, $c_P$ is the coefficient of the Pauli string $P$.
- $N$: the number of beads in the folding notebook and the number of oscillator states in the deuteron notebook. Where $N$ also counts shots, the notebooks write $N_\text{shots}$.
- $n$: the number of cities in the traveling salesman notebook, the number of qubits in the folding notebook, and the index of an oscillator state $\lvert n\rangle$ in the deuteron notebook.
- $k$: the index of a QAOA layer in the product formula, and the weight of a Pauli term (the number of qubits that it acts on) in the traveling salesman and folding notebooks. In the deuteron notebook it numbers the rotations $G_k$, and in the hydrogen notebook the qubits, the spin orbitals, and the excitation operators $\tau_k$.
- $q$, $r$, $T$: their rows below give each meaning and its notebook.

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $1s$ | the lowest orbital of a hydrogen atom | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $c$ (traveling salesman) | a city, numbered from 0 to $n-1$. City 0 is the fixed start, so the bits use $c=1,\ldots,n-1$ | n/a | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $c$, $c_i$ (folding) | the number of choices of a bead, and of bead $i$, the entries of the cardinality vector $(c_0,\ldots,c_{N-1})$ | 1 | [folding](notebooks/folding.ipynb) |
| $c_n$ (deuteron) | the amplitude of the oscillator state $\lvert n\rangle$, as in $c_0=\cos\theta_0$ (Unit 1 writes $c_x$ for the amplitude of $\lvert x\rangle$) | 1 | [deuteron](notebooks/deuteron.ipynb) |
| $c_P$ (deuteron, hydrogen) | the coefficient of the Pauli string $P$ in $\mathcal H$, in the shot-noise formula | MeV (deuteron), Ha (hydrogen) | [deuteron](notebooks/deuteron.ipynb) |
| $d(a,b)$, $\max d$ | the cost of travel from city $a$ to city $b$, and the largest such cost | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $E(x)$ (traveling salesman) | the cost of the bitstring $x$ in QUBO form, $x^TQx$ plus a constant: the cost function $C(x)$ of Unit 1, Notebook 08, written for this problem | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $g$ (folding) | the group size of the block-unary code, $g=3$. In Unit 1, $g$ is a Gray code | 1 | [folding](notebooks/folding.ipynb) |
| $G_k$, $G$ | the matrix $G$ in the rotation $e^{\theta G}$: in the deuteron notebook the real antisymmetric matrix $G_k$ that moves amplitude between $\lvert k\rangle$ and $\lvert k+1\rangle$, and in the hydrogen notebook $G=T-T^\dagger$ | n/a | [deuteron](notebooks/deuteron.ipynb), [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $h_{pq}$ | the one-electron integrals of $\mathrm{H_2}$: the kinetic energy and the attraction to the nuclei, for an electron that moves from orbital $q$ to orbital $p$ | Ha | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\hbar\omega$ | the spacing of the energy levels of the harmonic oscillator, 7 MeV | MeV | [deuteron](notebooks/deuteron.ipynb) |
| $H_C$ (traveling salesman, folding) | the cost Hamiltonian: the Ising form of the tour cost or of the fold energy, with the penalty terms. Unit 2 uses $H_C$ for the Max-Cut cost | n/a | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $H_M$ | the QAOA mixer $\sum_i X_i$ of Unit 2. With the unary code, the folding notebook uses the XY mixer instead | n/a | [Unit 2 QAOA](../02-Assembling/notebooks/qaoa.ipynb) |
| $i$, $j$ (folding) | the positions of two beads along the chain | 1 | [folding](notebooks/folding.ipynb) |
| $\lvert n\rangle$, $n$ (deuteron) | the oscillator state number $n$, with $n=0,1,\ldots,N-1$ in a basis of $N$ states | n/a | [deuteron](notebooks/deuteron.ipynb) |
| $n$ (folding) | the number of qubits of the encoded chain, which has $2^n$ bitstrings | 1 | [folding](notebooks/folding.ipynb) |
| $n$ (traveling salesman) | the number of cities | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $N$ (deuteron) | the number of oscillator states kept, a power of two | 1 | [deuteron](notebooks/deuteron.ipynb) |
| $N$ (folding) | the number of beads | 1 | [folding](notebooks/folding.ipynb) |
| $N_\text{shots}$ (deuteron, hydrogen) | the number of shots for each Pauli term, in the shot-noise formula | 1 | [deuteron](notebooks/deuteron.ipynb) |
| $p$, $q$, $r$, $s$ (hydrogen) | the indices of the four spin orbitals, from 0 to 3. In QAOA, $p$ is the number of layers, as in Unit 2 | 1 | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $(pq\vert rs)$ | the two-electron integrals of $\mathrm{H_2}$, the repulsion between two electrons | Ha | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $q$ (deuteron) | the number of qubits of a register, which has $2^q$ basis states | 1 | [deuteron](notebooks/deuteron.ipynb) |
| $q$, $r$ (folding) | the choice of a bead, $r\in\{0,\ldots,c-1\}$: the bead sits on site number $r$ of its color. The contact terms write the choice of a second bead as $q$ | 1 | [folding](notebooks/folding.ipynb) |
| $Q$ | the matrix of a QUBO cost $x^TQx$ | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $R$ | the distance between the two protons of $\mathrm{H_2}$, the bond length | Å | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $s_r$, $s_c$ (traveling salesman) | the numbers of 1s in the row and in the column of one entry of the table, before the entry changes, in the repair argument of Step 2 | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $t$ (traveling salesman) | a step of the tour, from 0 to $n-1$. Step 0 holds city 0, so the bits use $t=1,\ldots,n-1$ | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $T$ (deuteron) | the kinetic energy operator, whose matrix entries are in MeV | n/a | [deuteron](notebooks/deuteron.ipynb) |
| $T$ (hydrogen) | the double excitation operator, which moves both electrons from $\sigma_g$ to $\sigma_u$ | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $V$ | the contact potential of the deuteron, which acts on $\lvert 0\rangle$ only | n/a | [deuteron](notebooks/deuteron.ipynb) |
| $V_0$ | the strength of the contact potential $V$, $V_0 = 5.687$ MeV | MeV | [deuteron](notebooks/deuteron.ipynb) |
| $x_{c,t}$ | the bit that is 1 if city $c$ is visited at step $t$ | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $x_k$ (hydrogen) | the occupation of spin orbital $k$, 0 or 1 | 1 | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $y_{i,r}$ | 1 when bead $i$ takes choice $r$, else 0. In unary it is one bit, and in binary and BU it is a product of bits | 1 | [folding](notebooks/folding.ipynb) |
| $\beta$, $\gamma$, $\boldsymbol\beta$, $\boldsymbol\gamma$ | the mixer angle and the cost angle of one QAOA layer, as in Unit 2, and the lists of these angles over all $p$ layers | rad | [traveling-salesman](notebooks/traveling-salesman.ipynb) |
| $\varepsilon$ | the energy of one contact between two H beads, the unit of fold energy ($\varepsilon=1$) | 1 | [folding](notebooks/folding.ipynb) |
| $\theta$, $\theta_k$, $\boldsymbol\theta$ | an angle of an ansatz, the angle of the rotation $e^{\theta_k G_k}$ (deuteron) or of the excitation $\tau_k$ (hydrogen), and the list of all angles of an ansatz | rad | [deuteron](notebooks/deuteron.ipynb) |
| $\lambda$ (traveling salesman, folding) | the penalty weight, as in Unit 1: $\lambda = 2\max d$ on the scaled costs (so $\lambda=2$) in the traveling salesman notebook, and $\lambda = 3$ (`LAM` in `scripts/folding/ops.py`) in the folding notebook | 1 | [traveling-salesman](notebooks/traveling-salesman.ipynb), [folding](notebooks/folding.ipynb) |
| $\sigma_g$, $\sigma_u$ | the bonding and the antibonding orbital of $\mathrm{H_2}$. In Unit 1, $\sigma$ with a subscript is a standard error | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\tau_k$ (hydrogen) | an excitation operator in a UCC ansatz: the double excitation $T$ or a single excitation | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\uparrow$, $\downarrow$ | spin up and spin down | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\lceil y\rceil$ | the ceiling of $y$, the smallest integer that is at least $y$ | n/a | [folding](notebooks/folding.ipynb) |
| $\lvert\text{doubly excited}\rangle$ | the state with both electrons in $\sigma_u$: the occupation pattern `1010` | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\lvert\text{HF}\rangle$ | the Hartree-Fock state | n/a | [hydrogen-molecule](notebooks/hydrogen-molecule.ipynb) |
| $\lvert\text{start}\rangle$ | the state that an ansatz circuit starts from | n/a | [deuteron](notebooks/deuteron.ipynb) |
