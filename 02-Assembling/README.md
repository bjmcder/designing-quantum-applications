# Unit 2: Assembling algorithms

By the end of this unit you will be able to take a hidden bitstring, a marked item, or a lowest-energy problem and solve it with a short circuit. You will run the circuit on a simulator or on `ibm_rensselaer`, and explain why the measured counts match theory. Each notebook combines pieces from Unit 1: oracles, phase, interference, rotations, and expectation values. Unit 3 applies these algorithms to molecules, nuclei, and optimization problems.

## Before you start

The notebooks assume the Unit 1 notebooks listed in the table below, plus eigenvalues and eigenvectors from linear algebra. Every notebook also assumes that you read bitstrings with qubit 0 on the right, as in [Unit 1, Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb). Notation follows the [Unit 1 Glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols). The [Glossary of symbols](#glossary-of-symbols) of this README lists the symbols that this unit adds, and the [Glossary of terms](#glossary-of-terms) lists the terms that its notebooks define.

If any item is rusty, try three quick checks:

1. A control qubit starts in $\lvert +\rangle$ and receives a phase $e^{i\pi}$ on its $\lvert 1\rangle$ part. After a Hadamard gate, what is the probability of measuring 1?
2. What state does a Hadamard gate make from $\lvert -\rangle$?
3. In the Qiskit bitstring `110`, which qubits hold a 1?

Answers: probability 1, because the phase turns $\lvert +\rangle$ into $\lvert -\rangle$ and the Hadamard gate turns that into $\lvert 1\rangle$. Then $\lvert 1\rangle$. Then qubits 1 and 2.

## The notebooks

The folder lists the notebooks alphabetically. The order below follows the dependencies that the notebooks state. The column # numbers the notebooks of this unit, and the Builds on column names each notebook in full.

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 1 | [Phase kickback](notebooks/phase_kickback.ipynb) | predict the measured probability when a controlled gate puts a phase on its control qubit | Unit 1 Notebooks 02, 04, 06, 07 |
| 2 | [Deutsch-Jozsa](notebooks/deutsch_jozsa.ipynb) | decide with one oracle call whether a hidden function gives the same output for every input or gives 0 for exactly half of its inputs | Phase kickback, and Unit 1 Notebooks 00, 02, 04, 06 |
| 3 | [Bernstein-Vazirani](notebooks/bernstein_vazirani.ipynb) | recover a hidden bitstring with one oracle call | Deutsch-Jozsa, and Unit 1 Notebooks 00, 02, 04, 06 |
| 4 | [Simon](notebooks/simon.ipynb) | find a hidden XOR mask from random measured strings | Deutsch-Jozsa, Bernstein-Vazirani, and Unit 1 Notebooks 02, 06 |
| 5 | [Grover](notebooks/grover.ipynb) | choose the number of search iterations and predict the success probability | Phase kickback, Deutsch-Jozsa, and Unit 1 Notebooks 02, 04, 06 |
| 6 | [Phase estimation](notebooks/phase_estimation.ipynb) | read the phase of an eigenvalue as binary digits from extra control qubits | Phase kickback, and Unit 1 Notebooks 00, 04, 07 |
| 7 | [VQE](notebooks/vqa.ipynb) | minimize an energy over circuit angles and compare two circuit designs | Unit 1 Notebooks 04, 07 to 10 |
| 8 | [QAOA](notebooks/qaoa.ipynb) | turn the problem of splitting a network into two groups with the most links between them into a Hamiltonian, and sample candidate splits | VQE, and Unit 1 Notebooks 01, 07 to 09 |

Notebook 1 states that it is the engine behind notebooks 2, 3, and 6, and the usual way to build the phase oracle for notebook 5. Notebook 3 uses the same circuit as notebook 2. Notebook 8 compares itself with notebook 7. Notebooks 4 and 5 do not cite each other.

Notebooks 1 to 6 read counts from the Sampler. Notebooks 7 and 8 use the Estimator, as in [Unit 1, Notebook 09](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb).

## What the notebooks contain

Each notebook opens with "Before you start": the notebooks it builds on, two or three quick questions with answers, and what you will be able to do at the end. It then states the problem, explains the method, and builds the circuit in numbered steps. The Hadamard-transform, QFT, Grover-reflection, and Simon partial-measurement derivations sit before the steps that use them. A run cell compares the counts or energies with theory. Each notebook ends with "What you can now do" and a table of the terms it introduced, or says that it introduces none (Bernstein-Vazirani).

None of the notebooks has graded exercises. Notebooks 2, 3, 4, 6, 7, and 8 end with suggestions to change a setting and rerun, such as a new hidden string, and every suggestion has a written answer. In each of them the order is the same: the suggestions, their answers, and then "What you can now do". Notebooks 7 and 8 list five and six suggestions.

## Running the notebooks

Finish the setup in [00-Setup-Start-Here](../00-Setup-Start-Here/README.md) first. Then start Jupyter from the repository root with `uv run jupyter lab`, as in step 7 of [Option A of the root README](../README.md#option-a-local-installation-with-uv). That way the kernel, the Python process that runs a notebook's code (see the [Setup glossary](../00-Setup-Start-Here/README.md#glossary-of-terms)), uses the course environment. In VS Code, select the Python of the `.venv` folder in the repository root as the kernel.

Open each notebook from its own folder, `02-Assembling/notebooks`. This is the default in Jupyter and VS Code. Each notebook runs its circuits through `scripts/_common.py`, and its Setup cell finds that file in `../scripts`. If the Setup cell stops with `ModuleNotFoundError: No module named '_common'`, the kernel was started in another folder: open the notebook again from `02-Assembling/notebooks`. The `use_hardware` switch in the `SETTINGS` cell chooses simulator or hardware, as [Simulator or hardware](#simulator-or-hardware) describes.

## Running the scripts

Each notebook has a script with the same name in `scripts/`. All scripts share the helper file `_common.py`. Run them from the `scripts` folder. These commands start at the repository root:

```bash
cd 02-Assembling/scripts
uv run python grover.py
uv run python grover.py --qubits 4 --marked 5
uv run python grover.py --hardware
uv run python grover.py --help
```

The `uv run` prefix runs the script in the pinned environment of the project, as [Option A of the root README](../README.md#option-a-local-installation-with-uv) explains. If you use [Option C of the root README](../README.md#option-c-bring-your-own-environment), your own Python setup, write `python` without `uv run`.

Every script accepts these options. `--help` prints all of them with their defaults.

- `--shots N`: the number of shots per circuit. In `vqa.py`, it only sets the Estimator precision $1/\sqrt{\text{shots}}$ (the target standard error of [Unit 1, Notebook 09](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb)), and it is not a shot count. In `qaoa.py`, it sets that precision for the optimizer loop and is a real shot count for the final Sampler run.
- `--seed N`: the seed of the run's random generator (default 1).
- `--hardware`: run on IBM hardware as well as on Aer. For `vqa.py` and `qaoa.py`, run on hardware instead of Aer.
- `--backend NAME`: the IBM device for `--hardware` (default `ibm_rensselaer`, the campus quantum computer).
- `--name NAME`: the name of the saved IBM account to use (default `default`), from the token setup in `00-Setup-Start-Here`.

The six Sampler scripts, `phase_kickback.py`, `deutsch_jozsa.py`, `bernstein_vazirani.py`, `simon.py`, `grover.py`, and `phase_estimation.py`, also accept `--poll-interval S`, the seconds between checks of a hardware job's status. These flags are specific to each script, and `--help` explains each one:

| Script | Extra flags |
|---|---|
| `deutsch_jozsa.py` | `--qubits`, `--oracle`, `--mask`, `--flip` |
| `bernstein_vazirani.py`, `simon.py` | `--qubits`, `--secret` |
| `grover.py` | `--qubits`, `--marked`, `--iterations` |
| `phase_estimation.py` | `--counting`, `--theta` |
| `phase_kickback.py` | `--phases` |
| `vqa.py` | `--hamiltonian`, `--qubits`, `--mode`, `--maxiter`, `--starts`, `--outdir`, `--plot`, `--show` |
| `qaoa.py` | `--graph`, `--mode`, `--maxiter`, `--starts`, `--outdir`, `--plot`, `--show` |

In `vqa.py` and `qaoa.py`, `--mode` chooses how hardware jobs are grouped (next section), and `--maxiter` is the largest number of COBYLA evaluations. `--starts` is the number of random starting points (in `vqa.py`, the starting points that batch mode screens). Each run saves its results as a JSON file in `--outdir` (default: `vqa_results` or `qaoa_results` next to the script). `--plot` runs nothing and draws every saved run of that folder into one figure, and `--show` also opens the figure in a window.

## Simulator or hardware

Every notebook and every script runs only on the noiseless Aer simulator by default. Each one has exactly one switch for a run on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `use_hardware=True` in the `SETTINGS` cell near the top. The default is `use_hardware=False`.
- Script: add `--hardware`. The option `--backend NAME` chooses the device and has an effect only together with `--hardware`. Without `--hardware`, the script prints one line that says it ignores `--backend`, and runs on the simulator.

All eight notebooks, including VQE and QAOA, keep their simulator run and add a hardware run when the switch is on. The six Sampler scripts do the same. The two variational scripts, `vqa.py` and `qaoa.py`, are different: with `--hardware` they run on hardware instead of Aer. There, `--mode` chooses the [execution mode](#glossary-of-terms), the way the hardware jobs are grouped: `job`, `session` (the default), or `batch`. `qaoa.py` offers only `job` and `session`, because its optimizer loop is a chain of dependent jobs, which a batch does not speed up. The VQE and QAOA notebooks set the same choice with `hardware_mode`.

Each notebook and script also has one constant, `SEED = 1`. Every random choice on the simulator, including the shot sampling and the random starting angles of VQE and QAOA, comes from a generator made from it, so a second run prints the same numbers. A script run has one generator. The VQE and QAOA notebooks start a new generator from `SEED` for each run that matches a script run, on Aer or on hardware, and one more for the checks before Step 6. A notebook passes the seed as `seed` in its `SETTINGS` cell, and the script option `--seed` changes it. With the same seed, the VQE notebook prints the same numbers as `python vqa.py --hamiltonian NAME` for each Hamiltonian, and the QAOA notebook prints the same numbers as `python qaoa.py`. A run on hardware is never reproducible by seed, because the device adds its own noise.

For a hardware run, you need a saved IBM token (see `00-Setup-Start-Here`). Hardware jobs wait in a queue. In the six Sampler notebooks and scripts, the job ID is saved as soon as a job is submitted, so you can stop waiting and retrieve the result later with `00-Setup-Start-Here/05_retrieve_job.py`. The VQE and QAOA notebooks and scripts do not save job IDs, so script 05 cannot retrieve a VQE or QAOA hardware run that you stopped.

**Where a run happens.** The six Sampler notebooks call `run_experiments(circuits, args, report, rng)` from `_common.py`. The Phase kickback notebook explains its four arguments in Step 6.

## Glossary of terms

Each notebook ends with its own table, "Terms introduced in this notebook". This glossary collects those tables in alphabetical order, and the First use column links the notebook that defines each term. Unit 1 terms keep their definitions in the [Unit 1 Glossary of terms](../01-Building-Blocks/README.md#glossary-of-terms).

| Term | Definition | First use |
|---|---|---|
| 2-to-1 function | a function for which exactly two inputs give each output that occurs. Here the two inputs differ by the hidden string $s$ | [simon](notebooks/simon.ipynb) |
| ansatz | a parameterized circuit $U(\boldsymbol\theta)$ that prepares the trial states of a variational algorithm | [vqa](notebooks/vqa.ipynb) |
| antiferromagnet | a chain whose neighbors lower their energy by disagreeing | [vqa](notebooks/vqa.ipynb) |
| approximation ratio | the average cut size of the sampled bitstrings divided by the max cut of the graph | [qaoa](notebooks/qaoa.ipynb) |
| balanced function | a function $f$ that returns 0 for exactly half of its inputs and 1 for the other half | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| barren plateau | a region of the energy landscape where the energy barely changes when the angles change, so the optimizer has no direction to follow | [vqa](notebooks/vqa.ipynb) |
| batch | a set of jobs that are all known in advance and that the service schedules together | [vqa](notebooks/vqa.ipynb) |
| binary fraction | a number written with bits after the binary point: $0.b_1b_2\cdots b_t=\sum_i b_i2^{-i}$ | [phase_estimation](notebooks/phase_estimation.ipynb) |
| bit oracle | the oracle $U_f$ of Unit 1, $(x, y) \to (x, y \oplus f(x))$, which XORs $f(x)$ into an ancilla bit | [phase_kickback](notebooks/phase_kickback.ipynb) |
| bond | a pair of neighboring sites of the chain | [vqa](notebooks/vqa.ipynb) |
| COBYLA | Constrained Optimization BY Linear Approximations: an optimizer in SciPy that needs only energy values, not their slopes, which suits noisy energies | [vqa](notebooks/vqa.ipynb) |
| collision | two different inputs with the same output | [simon](notebooks/simon.ipynb) |
| constant function | a function $f$ whose value $f(x)$ is the same for every input $x$ | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| controlled-phase gate | CP($\varphi$), `circuit.cp(phi, control, target)`: multiplies $\lvert 11\rangle$ by $e^{i\varphi}$ and leaves the other three basis states unchanged | [phase_kickback](notebooks/phase_kickback.ipynb) |
| cost Hamiltonian | a diagonal Hamiltonian $H_C$ (Unit 1, Notebook 08) whose energy for each bitstring is the cost of that bitstring, so its ground state is the best answer. For Max-Cut the cost is minus the cut size | [qaoa](notebooks/qaoa.ipynb) |
| cost layer | the gate $e^{-i\gamma H_C}$, which gives each bitstring a phase proportional to its energy. For Max-Cut it is one $R_{zz}(\gamma)$ per edge | [qaoa](notebooks/qaoa.ipynb) |
| counting qubit | one of the $t$ qubits of phase estimation that start in $\lvert +\rangle$, control $U^{2^k}$, and end holding a binary digit of $\theta$ | [phase_estimation](notebooks/phase_estimation.ipynb) |
| cut | (verb) an edge is cut when its two nodes are in different groups. (noun) a split of the nodes of a graph into two groups, whose size is the number of edges that it cuts | [qaoa](notebooks/qaoa.ipynb) |
| depth | the number of layers of gates in a circuit, where the gates of one layer act on different qubits and can run at the same time | [vqa](notebooks/vqa.ipynb) |
| diffuser | the second step of a Grover iteration: $H^{\otimes n}$, a sign flip of $\lvert 0\cdots0\rangle$, $H^{\otimes n}$. It reflects each amplitude about the mean amplitude, up to a global sign | [grover](notebooks/grover.ipynb) |
| dot product mod 2 | $x\cdot y=\sum_i x_iy_i \bmod 2$: the parity of the number of positions where $x$ and $y$ both have a 1 | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| edge | one line of a graph, joining two nodes | [qaoa](notebooks/qaoa.ipynb) |
| eigenstate | an eigenvector of an operator, used as a qubit state. The operator only multiplies it by a number (the eigenvalue) | [phase_kickback](notebooks/phase_kickback.ipynb) |
| execution mode | the way the jobs of one run are grouped on IBM hardware: job mode, session, or batch | [vqa](notebooks/vqa.ipynb) |
| expressibility | the range of states that an ansatz can reach | [vqa](notebooks/vqa.ipynb) |
| ferromagnet | a chain whose neighbors lower their energy by agreeing | [vqa](notebooks/vqa.ipynb) |
| frustration | the property of a graph that no coloring cuts every edge, as in a triangle | [qaoa](notebooks/qaoa.ipynb) |
| Gaussian elimination over GF(2) | ordinary elimination of a system of linear equations, done with the arithmetic of GF(2), so subtracting one equation from another is XOR-ing them | [simon](notebooks/simon.ipynb) |
| GF(2) | the Galois field of two elements: the number system with only the values 0 and 1, where addition is XOR and multiplication is AND | [simon](notebooks/simon.ipynb) |
| graph | a set of points (nodes) joined by lines (edges) | [qaoa](notebooks/qaoa.ipynb) |
| Grover iteration | one oracle call (flip the sign of each marked state) followed by one diffuser | [grover](notebooks/grover.ipynb) |
| hardware-efficient ansatz | an ansatz of $R_y$ and $R_z$ rotation layers separated by ladders of CX gates between neighboring qubits | [vqa](notebooks/vqa.ipynb) |
| Heisenberg model | a chain of spins with the pair energy $X_iX_{i+1}+Y_iY_{i+1}+Z_iZ_{i+1}$ between neighbors | [vqa](notebooks/vqa.ipynb) |
| inverse QFT | the conjugate transpose $\mathrm{QFT}^\dagger$ of the QFT. It turns the phase pattern $2^{-t/2}\sum_y e^{2\pi i\,jy/2^t}\lvert y\rangle$ back into $\lvert j\rangle$ | [phase_estimation](notebooks/phase_estimation.ipynb) |
| Ising chain | the chain of spins with the energy $-\sum_i X_iX_{i+1}-0.5\sum_i X_i$. Its ground state is a product state | [vqa](notebooks/vqa.ipynb) |
| iteration count | the number $k$ of Grover iterations in the circuit | [grover](notebooks/grover.ipynb) |
| job mode | the execution mode in which each job is queued on its own | [vqa](notebooks/vqa.ipynb) |
| marked item | an item that the oracle recognizes. The search looks for one of the $M$ marked items among $N$ | [grover](notebooks/grover.ipynb) |
| max cut | the largest size of a cut of a graph, the answer to Max-Cut | [qaoa](notebooks/qaoa.ipynb) |
| Max-Cut | the problem of splitting the nodes of a graph into two groups so that as many edges as possible are cut | [qaoa](notebooks/qaoa.ipynb) |
| mixer layer | the gate $e^{-i\beta H_M}$, which moves amplitude between bitstrings. With $H_M=\sum_i X_i$, as for Max-Cut, it is one $R_x(2\beta)$ per qubit | [qaoa](notebooks/qaoa.ipynb) |
| node | one point of a graph. In the QAOA notebook each node is one qubit | [qaoa](notebooks/qaoa.ipynb) |
| $n$-qubit Hadamard transform | the action of one Hadamard gate on each of $n$ qubits: $H^{\otimes n}\lvert x\rangle=2^{-n/2}\sum_y(-1)^{x\cdot y}\lvert y\rangle$ | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| phase kickback | the effect of a controlled gate whose target is in an eigenstate of $U$: the eigenvalue phase moves to the control qubit, and the target is unchanged | [phase_kickback](notebooks/phase_kickback.ipynb) |
| phase oracle | an oracle that multiplies $\lvert x\rangle$ by $(-1)^{f(x)}$ and needs no ancilla | [phase_kickback](notebooks/phase_kickback.ipynb) |
| product ansatz | an ansatz with one rotation per qubit and no two-qubit gates, so it can prepare only product states | [vqa](notebooks/vqa.ipynb) |
| Quantum Approximate Optimization Algorithm (QAOA) | a variational algorithm whose circuit alternates cost layers and mixer layers. Sampling the tuned circuit gives candidate answers | [qaoa](notebooks/qaoa.ipynb) |
| quantum Fourier transform (QFT) | the unitary that sends $\lvert j\rangle$ to $2^{-t/2}\sum_y e^{2\pi i\,jy/2^t}\lvert y\rangle$ on $t$ qubits, `QFTGate(t)` in Qiskit | [phase_estimation](notebooks/phase_estimation.ipynb) |
| quantum phase estimation (QPE) | a circuit that estimates the eigenvalue phase $\theta$ of a unitary $U$ to $t$ bits: $t$ counting qubits pick up phases by phase kickback, and an inverse QFT turns them into the binary digits of $\theta$ | [phase_estimation](notebooks/phase_estimation.ipynb) |
| reflection | the operator $\mathcal R_a=2\lvert a\rangle\langle a\rvert-I$ about a unit vector $\lvert a\rangle$: it keeps $\lvert a\rangle$ and flips the sign of every vector orthogonal to it | [grover](notebooks/grover.ipynb) |
| session | a reservation of the backend for a chain of jobs, so each job can depend on the last result without a new queue wait | [vqa](notebooks/vqa.ipynb) |
| shot noise | the random variation of a measured result that comes from a finite number of shots. For the fraction of the shots that give one outcome, its typical size is the scatter of Unit 1, Notebook 00 | [phase_estimation](notebooks/phase_estimation.ipynb) |
| singlet | the entangled two-spin state $(\lvert 01\rangle-\lvert 10\rangle)/\sqrt2$, the ground state of the two-spin Heisenberg model, with energy $-3$ | [vqa](notebooks/vqa.ipynb) |
| site | one position in the row of spins. Each site holds one spin, so one qubit | [vqa](notebooks/vqa.ipynb) |
| spin | a tiny built-in magnet of an atom, pictured as an arrow that points up or down (one spin is one qubit here) | [vqa](notebooks/vqa.ipynb) |
| triplet states | the three two-spin states $\lvert 00\rangle$, $\lvert 11\rangle$, and $(\lvert 01\rangle+\lvert 10\rangle)/\sqrt2$, each with Heisenberg pair energy $+1$ | [vqa](notebooks/vqa.ipynb) |
| variational algorithm | a loop in which a classical optimizer tunes the angles of a circuit to lower a measured value, such as the energy. Also called a variational quantum algorithm. VQE is one | [vqa](notebooks/vqa.ipynb) |
| variational principle | for every normalized state, $\langle\psi\vert\mathcal H\vert\psi\rangle \ge E_0$, so a minimized energy approaches $E_0$ from above | [vqa](notebooks/vqa.ipynb) |
| Variational Quantum Eigensolver (VQE) | an algorithm that estimates the ground-state energy from above by minimizing the measured energy $E(\boldsymbol\theta)$ of a parameterized circuit with a classical optimizer | [vqa](notebooks/vqa.ipynb) |

## Glossary of symbols

This table lists the symbols that this unit adds to the [Unit 1 Glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols). Some letters mean different things in different notebooks, and their rows say which notebook uses which meaning. The rows are in the order Latin letters, Greek letters, and then operators and brackets. A Units entry of 1 means a pure number with no units, and n/a means an operator, a state, a set, or a label, which has no units.

Watch for these letters, which change meaning between notebooks:

- $N$: the number of items in Grover, $2^t$ in phase estimation, and the number of shots elsewhere. In the Bernstein-Vazirani and Simon code, the constant `N` is the $n$ of the text.
- $s$: a hidden string in Deutsch-Jozsa, Bernstein-Vazirani, and Simon. In Grover, $\lvert s\rangle$ is the uniform start state.
- $\theta$: an angle in radians in Grover, a phase in turns in phase estimation, and the ansatz angles $\boldsymbol\theta$ in VQE.
- $j$: a bit position in Deutsch-Jozsa and Simon, and the integer that the counting register holds in phase estimation.
- $z$: an $n$-bit string in the Deutsch-Jozsa sum, an output value of $f$ in Simon, and the bitstring that the qubits hold in QAOA.
- $k$, $E$, $M$, $O$, $U$, $\beta$, and $\gamma$: their rows below give each meaning and its notebook.

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $b$ (Deutsch-Jozsa) | the flip bit of a balanced Deutsch-Jozsa oracle, $f(x)=(s\cdot x)\oplus b$ | 1 | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $b_i$ (phase estimation) | binary digit $i$ of $\theta$ after the binary point, $\theta=0.b_1b_2\cdots b_t$, with $i=1,\ldots,t$ | 1 | [phase_estimation](notebooks/phase_estimation.ipynb) |
| $\text{cut}(z)$, max cut, $\langle\text{cut}\rangle$ | the number of edges of a graph that the bitstring $z$ cuts, its largest value over all $z$, and its average over the sampled bitstrings | 1 | [qaoa](notebooks/qaoa.ipynb) |
| $D$ | the Grover diffuser $H^{\otimes n}(I-2\lvert 0\cdots0\rangle\langle 0\cdots0\rvert)H^{\otimes n}$ | n/a | [grover](notebooks/grover.ipynb) |
| $E$ (QAOA) | the set of edges of a graph, as in $\sum_{(i,j)\in E}$. The energies $E_0$ and $E(\boldsymbol\theta)$ keep their Unit 1 meaning, in QAOA too | n/a | [qaoa](notebooks/qaoa.ipynb) |
| $f$ | the hidden function that an oracle computes | n/a | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $h_{i,i+1}$ | the Heisenberg pair energy $X_iX_{i+1}+Y_iY_{i+1}+Z_iZ_{i+1}$ of the neighbors $i$ and $i+1$ | 1 | [vqa](notebooks/vqa.ipynb) |
| $H_C$ (QAOA) | the cost Hamiltonian $\sum_{(i,j)\in E}(Z_iZ_j-1)/2$, whose energy for each bitstring is minus its cut size | n/a | [qaoa](notebooks/qaoa.ipynb) |
| $H_\text{Heis}$ | the Hamiltonian of the Heisenberg chain, $\sum_i h_{i,i+1}$ | n/a | [vqa](notebooks/vqa.ipynb) |
| $H_\text{Ising}$ | the Hamiltonian of the Ising chain, $-\sum_i X_iX_{i+1}-0.5\sum_i X_i$ | n/a | [vqa](notebooks/vqa.ipynb) |
| $H_M$ (QAOA) | the mixer $\sum_i X_i$, the operator of the mixer layer $e^{-i\beta H_M}$ | n/a | [qaoa](notebooks/qaoa.ipynb) |
| $j$ (Deutsch-Jozsa, Simon) | a bit position of an $n$-bit string, as in $z_j$ or $x_j$ | 1 | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb), [simon](notebooks/simon.ipynb) |
| $j$, $j'$ (phase estimation) | the integer that the counting register holds, from 0 to $2^t-1$, and a second such integer, used for a measured outcome | 1 | [phase_estimation](notebooks/phase_estimation.ipynb) |
| $k$ | in Grover, the number of iterations; in phase estimation, the index of a counting qubit, which controls $U$ applied $2^k$ times | 1 | [grover](notebooks/grover.ipynb), [phase_estimation](notebooks/phase_estimation.ipynb) |
| $M$ (Grover) | the number of marked items; in Unit 1, $M$ is an operator written as a sum of Pauli strings | 1 | [grover](notebooks/grover.ipynb) |
| $N$ (Grover, phase estimation) | the number of items $2^n$ in Grover, and $2^t$ in phase estimation; in every other notebook $N$ is the number of shots | 1 | [grover](notebooks/grover.ipynb), [phase_estimation](notebooks/phase_estimation.ipynb) |
| $O$ (Grover) | the oracle of Grover's algorithm, which flips the sign of each marked basis state. In Unit 1, $O$ is an observable | n/a | [grover](notebooks/grover.ipynb) |
| $p$ (QAOA) | the number of QAOA layers, each one a cost layer and a mixer layer | 1 | [qaoa](notebooks/qaoa.ipynb) |
| $s$, $s_i$ | the hidden string of an oracle and its bit $i$: the mask of a balanced Deutsch-Jozsa oracle, the secret of Bernstein-Vazirani, and the XOR mask of Simon | n/a | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $\lvert s\rangle$ (Grover) | the uniform superposition $H^{\otimes n}\lvert 0\cdots0\rangle$ that starts the search | n/a | [grover](notebooks/grover.ipynb) |
| $t$ | the number of counting qubits, so the number of bits of the phase estimate | 1 | [phase_estimation](notebooks/phase_estimation.ipynb) |
| $U$ | a unitary gate. In phase kickback and phase estimation the target qubit starts in one of its eigenstates. In VQE, $U(\boldsymbol\theta)$ is the ansatz | n/a | [phase_kickback](notebooks/phase_kickback.ipynb), [vqa](notebooks/vqa.ipynb) |
| $\lvert u\rangle$, $\lvert w\rangle$ | the equal superpositions of the unmarked and of the marked items | n/a | [grover](notebooks/grover.ipynb) |
| $x'$ (Simon) | one input of the pair $\{x', x'\oplus s\}$ that a measured output value leaves | n/a | [simon](notebooks/simon.ipynb) |
| $x_z$, $\lvert\phi_z\rangle$ | one of the two inputs with $f(x)=z$ in Simon, and the state $(\lvert x_z\rangle+\lvert x_z\oplus s\rangle)/\sqrt2$ | n/a | [simon](notebooks/simon.ipynb) |
| $y$ | a measured bitstring of the input register. In the oracle formula $U_f\lvert x\rangle\lvert y\rangle$, $y$ is the ancilla bit, as in Unit 1 | n/a | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $z$ | an $n$-bit string: in the Deutsch-Jozsa sum $\sum_x(-1)^{x\cdot z}$, an output value of $f$ in Simon, and the bitstring that the qubits hold in QAOA, as in $\text{cut}(z)$ | n/a | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb), [simon](notebooks/simon.ipynb), [qaoa](notebooks/qaoa.ipynb) |
| $\alpha$, $\beta$ (Grover) | the angles of two reflection lines in the plane of $\lvert u\rangle$ and $\lvert w\rangle$, measured from $\lvert u\rangle$ | rad | [grover](notebooks/grover.ipynb) |
| $\beta$ (QAOA) | the mixer angle of one QAOA layer, $e^{-i\beta H_M}$ | rad | [qaoa](notebooks/qaoa.ipynb) |
| $\gamma$ (QAOA) | the cost angle of one QAOA layer, $e^{-i\gamma H_C}$; in Unit 1, Notebook 04, $\gamma$ is a global phase | rad | [qaoa](notebooks/qaoa.ipynb) |
| $\delta_{y,s}$ | 1 if $y=s$ and 0 otherwise | 1 | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $\Delta$ (phase estimation) | the distance $2^t\theta-j'$ from $2^t\theta$ to an outcome $j'$ | 1 | [phase_estimation](notebooks/phase_estimation.ipynb) |
| $\theta$ (Grover) | the angle with $\sin\theta=\sqrt{M/N}$; each Grover iteration rotates the state by $2\theta$ | rad | [grover](notebooks/grover.ipynb) |
| $\theta$, $\hat\theta$ (phase estimation) | the eigenvalue phase in $U\lvert\psi\rangle=e^{2\pi i\theta}\lvert\psi\rangle$, a fraction of a full turn from 0 to 1, and its estimate $j/2^t$ read from the counting register | turns | [phase_estimation](notebooks/phase_estimation.ipynb) |
| $\mu$ | the mean of the amplitudes of all items | 1 | [grover](notebooks/grover.ipynb) |
| $\varphi$ (phase kickback) | the eigenvalue phase in $U\lvert\psi\rangle=e^{i\varphi}\lvert\psi\rangle$ | rad | [phase_kickback](notebooks/phase_kickback.ipynb) |
| $\lvert\psi\rangle$ (phase kickback, phase estimation) | an eigenstate of $U$ on the target qubit. In VQE, $\lvert\psi\rangle$ is any normalized state, as in Unit 1 | n/a | [phase_kickback](notebooks/phase_kickback.ipynb) |
| $H^{\otimes n}$ | a Hadamard gate on each of $n$ qubits, the $n$-qubit Hadamard transform | n/a | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
| $\mathcal R_a$ | the reflection $2\lvert a\rangle\langle a\rvert - I$ about the unit vector $\lvert a\rangle$; the script letter keeps it apart from the rotation gates $R_x$, $R_y$, $R_z$ | n/a | [grover](notebooks/grover.ipynb) |
| $s\cdot x$ | the dot product mod 2, $\sum_i s_ix_i \bmod 2$: the parity of the bits of $x$ that $s$ selects | 1 | [deutsch_jozsa](notebooks/deutsch_jozsa.ipynb) |
