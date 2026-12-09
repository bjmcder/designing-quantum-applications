# Unit 1: Building blocks

By the end of this unit you will be able to write a small problem in terms of
bits and operators, run it on a simulator on your own computer or on
`ibm_rensselaer` (the IBM quantum computer on the RPI campus), and check the
answer against a hand calculation. The unit starts with ordinary bits and the
logic you already know, and adds the quantum ingredients one at a time.
Units 2 and 3 use exactly these pieces to build algorithms and applications,
and Unit 4 holds optional advanced examples.

## Before you start

The notebooks assume:

- Python, including NumPy arrays and functions
- linear algebra: vectors, matrices, matrix products, transpose, inverse,
  determinant, trace, eigenvalues, eigenvectors, linear independence, basis,
  the dimension of a vector space, and the Cauchy-Schwarz inequality
  $|u \cdot v| \le |u|\,|v|$
- complex numbers: real and imaginary parts, the complex conjugate
  $\bar z$, the modulus $|z|$, Euler's formula
  $e^{i\varphi} = \cos\varphi + i\sin\varphi$, and the triangle inequality
  $|z_1 + z_2| \le |z_1| + |z_2|$
- calculus: the power series of $e^x$, $\cos x$, and $\sin x$ (used once, in
  Notebook 07)
- Boolean logic: NOT, AND, OR, XOR, and binary numbers
- probability: probability, mean, variance, and standard deviation.

No physics is assumed. Every quantum term is defined before it is used, in
the notebook listed in the [Glossary of terms](#glossary-of-terms), and every
symbol in the notebook listed in the [Glossary of symbols](#glossary-of-symbols).
Gate names that first appear in the transpiler's printouts, such as `u3`,
`rz`, and `sx`, get a one-line description where they appear and a full
definition in Notebook 07.

If any item above is rusty, three quick checks:

1. What is the product of the matrix $\begin{pmatrix}0&1\\1&0\end{pmatrix}$ and
   the vector $\begin{pmatrix}1\\0\end{pmatrix}$?
2. What is $|e^{i\pi/4}|$, and what is the complex conjugate of $e^{i\pi/4}$?
3. What is $1 \oplus 1$ (XOR)?

Answers: (1) $\begin{pmatrix}0\\1\end{pmatrix}$. (2) $1$ and $e^{-i\pi/4}$. (3) $0$.

## The recipe

The notebooks of this unit and of Unit 3, from single bits here to the
molecules in Unit 3, follow the same four steps. The Unit 2 notebooks build
each algorithm in numbered steps instead. The six of them that read counts
from the Sampler name the Execution and Analysis steps where they run their
circuits.

| Step | What you decide | Qiskit pieces |
|---|---|---|
| Encoding | Which qubit states stand for the objects in the problem, and the circuit that prepares the starting state | `QuantumCircuit` and its gates |
| Operator | What is applied to that state, and what is measured | gates; from Notebook 08 on, `SparsePauliOp` |
| Execution | Running the circuit on the simulator or on hardware | transpile, PUB, primitive (`Sampler` or `Estimator`), job (defined in Notebook 00; `Estimator` in Notebook 09) |
| Analysis | Turning the raw results into an answer and checking it against theory | counts, expectation values, standard errors |

Notebook 00 introduces the Execution steps and the counts-based Analysis.
Notebook 07 adds parameter sweeps. Notebook 09 adds the Estimator, layouts,
expectation values, and standard errors, and Notebook 10 adds several
observables per PUB. After that the steps are reused unchanged. In some problems the Operator step comes before the
Encoding step, because how you store the problem in qubits depends on the
operator. The hydrogen-molecule notebook in Unit 3 is one such case.

## The notebooks

Work through them in order. Each one builds on the ones listed in its last
column, which lists the notebooks whose results it uses directly. Each also
assumes everything those notebooks build on.

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 00 | [Bits and basis states](notebooks/00_Bits_and_Basis_States.ipynb) | write a bitstring as a vector, set and clear bits with $a^\dagger$ and $a$, and run a circuit | prerequisites |
| 01 | [One-bit operators](notebooks/01_One_Bit_Operators.ipynb) | derive $n$, $\bar n$, $I$, $X$, and $Z$ from $a^\dagger$ and $a$ | 00 |
| 02 | [Reversible logic](notebooks/02_Reversible_Logic.ipynb) | build CX, SWAP, and CCX from the same parts and compute any Boolean function reversibly | 01 |
| 03 | [Encodings](notebooks/03_Encodings.ipynb) | store a number or a choice in binary, Gray, or one-hot form and compare the costs | 00 to 02 |
| 04 | [Amplitudes and phase](notebooks/04_Amplitudes_and_Phase.ipynb) | compute measurement probabilities from amplitudes and explain what phase changes | 00 to 02 |
| 05 | [An operator that takes one state to another](notebooks/05_Rotation_From_Outer_Product.ipynb) | build a gate that takes any start state to any goal state | 01, 02, 04 |
| 06 | [Interference: H versus SX](notebooks/06_Interference_H_vs_SX.ipynb) | predict when amplitudes cancel, and measure in the X and Y bases | 04, 05 |
| 07 | [Rotations](notebooks/07_Rotations.ipynb) | write rotation gates as exponentials of Pauli operators and sweep their angles | 04, 06 |
| 08 | [Operators as Pauli sums](notebooks/08_Pauli_Sums.ipynb) | write any operator, or any cost function of bits, as a sum of Pauli strings | 01, 03, 07 |
| 09 | [Expectation values: Sampler versus Estimator](notebooks/09_Sampler_vs_Estimator.ipynb) | measure the average value of an operator, with its uncertainty, two ways | 06 to 08 |
| 10 | [Entanglement: Bell states](notebooks/10_Bell_States.ipynb) | tell entangled states from product states and from classical mixtures | 02, 09 |
| 11 | [Fermions](notebooks/11_Fermions.ipynb) | write operators for electrons or nucleons on qubits, with the correct signs | 01, 02, 04, 08 to 10 |

Notebooks 00 to 03 use only ordinary bits: every state is a bitstring, and
every operator maps bitstrings to bitstrings. Notebook 04 adds amplitudes and
phase: a qubit state can hold a complex number for each bitstring, and the
rest of the course depends on this.

## How each notebook is organized

1. **Before you start**: what the notebook assumes, two or three questions to
   test it, and what you will be able to do at the end.
2. **Concepts**: each new idea is motivated, defined, and then used in a
   worked example that ends with a check.
3. **The experiment**: the four steps of the recipe, run on the simulator.
4. **Exercises**: ordered from the same structure with new numbers, to new
   situations, to one that mixes in earlier notebooks. The last exercises
   use `ibm_rensselaer`.
5. **Solutions** to every exercise, and a table of the terms the notebook
   introduced.

## Running the notebooks

Finish the setup in [00-Setup-Start-Here](../00-Setup-Start-Here/README.md)
first. Then start Jupyter from the repository root with `uv run jupyter lab`,
as in step 7 of [Option A of the root README](../README.md#option-a-local-installation-with-uv).
That way the kernel, the Python process that runs a notebook's code (see the
[Setup glossary](../00-Setup-Start-Here/README.md#glossary-of-terms)), uses
the course environment. In VS Code, select the Python of the `.venv` folder in
the repository root as the kernel.

Open each notebook from its own folder (`01-Building-Blocks/notebooks`). This
is the default in Jupyter and VS Code. The helper file
`scripts/_runtime.py` decides where circuits run, as
[Simulator or hardware](#simulator-or-hardware) describes.

## Running the scripts

Each notebook has a script with the same number and name in `scripts/`, for
example `scripts/07_Rotations.py`. A script runs only the notebook's
experiment, with the same four steps and the same code, from the command line
and without the explanations. Run it from the `scripts` folder. These commands
start at the repository root:

```bash
cd 01-Building-Blocks/scripts
uv run python 07_Rotations.py              # Aer simulator only
uv run python 07_Rotations.py --hardware   # also ibm_rensselaer
uv run python 07_Rotations.py --help       # shots, precision, seed, backend, account name
```

The `uv run` prefix runs the script in the pinned environment of the project,
as [Option A of the root README](../README.md#option-a-local-installation-with-uv)
explains. If you use
[Option C of the root README](../README.md#option-c-bring-your-own-environment),
write `python` without `uv run`.

The options `--shots`, `--precision`, and `--seed` set the same values as
`shots`, `precision`, and `seed` in a notebook's `SETTINGS` cell.

## Simulator or hardware

Every notebook and every script runs only on the noiseless Aer simulator by
default, so it finishes in seconds. Each one has exactly one switch that also
runs it on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `use_hardware=True` in the `SETTINGS` cell near the top. The
  default is `use_hardware=False`.
- Script: add `--hardware`. The option `--backend NAME` chooses the device
  and has an effect only together with `--hardware`. Without `--hardware`,
  the script prints one line that says it ignores `--backend`, and runs on the simulator.

Each notebook and script also has one constant, `SEED = 1`. Every random
choice on the simulator comes from one generator made from it, so a second
run prints the same numbers. A notebook passes the seed as `seed` in its
`SETTINGS` cell, and the script option `--seed` changes it. A run on hardware
is never reproducible by seed, because the device adds its own noise.

The setup script `00-Setup-Start-Here/04_test_quantum.py` follows the same
rule. For a hardware run, you need a saved IBM token (see
`00-Setup-Start-Here`). Hardware jobs wait in a queue. The job
ID is saved as soon as a job is submitted, so you can stop waiting and
retrieve the result later with `00-Setup-Start-Here/05_retrieve_job.py`.
[Use a retrieved result in a notebook](../00-Setup-Start-Here/README.md#use-a-retrieved-result-in-a-notebook)
explains how to show that result in the notebook.

## Glossary of terms

Each notebook ends with its own table, "Terms introduced in this notebook". This glossary collects those tables in alphabetical order, and the First use column links the notebook that defines each term.

| Term | Definition | First use |
|---|---|---|
| $A_k$ | the operator $A$ on bit $k$, identity on every other bit | [02](notebooks/02_Reversible_Logic.ipynb) |
| amplitude | a complex entry of a state vector: $\alpha$ for $\lvert 0\rangle$, $\beta$ for $\lvert 1\rangle$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| ancilla | an extra bit that starts at 0 and receives a result | [02](notebooks/02_Reversible_Logic.ipynb) |
| angle between two states | the angle $\delta$ in $[0, \pi/2]$ with $\cos\delta = \lvert\langle\phi\vert\psi\rangle\rvert$; the Bloch-sphere points are $2\delta$ apart, so the overlap is $\cos^2$ of half the sphere angle | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| annihilation operator $a$ | clears a bit: $a\lvert 1\rangle = \lvert 0\rangle$, $a\lvert 0\rangle = 0$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| anticommutation relations | the rules that the fermion operators obey: any two of them anticommute, except that $c_p$ and $c_p^\dagger$ on the same orbital have anticommutator $I$; in symbols, $\{c_p, c_q\} = 0$, $\{c_p^\dagger, c_q^\dagger\} = 0$, $\{c_p, c_q^\dagger\} = \delta_{pq}I$ | [11](notebooks/11_Fermions.ipynb) |
| anticommutator | $\{A, B\} = AB + BA$; $A$ and $B$ anticommute when it is 0 | [11](notebooks/11_Fermions.ipynb) |
| anticommute | $AB = -BA$; $X$, $Y$, and $Z$ anticommute pairwise | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| associative | the grouping of several tensor products does not change the result | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| backend | anything that runs circuits: the Aer simulator or `ibm_rensselaer` | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| barrier | a Qiskit instruction that stops the transpiler from combining or canceling gates across it | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| basis state | the vector of one value of a bit: $\lvert 0\rangle = (1,0)^T$, $\lvert 1\rangle = (0,1)^T$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| Bell states | $\lvert\Phi^\pm\rangle = (\lvert 00\rangle \pm \lvert 11\rangle)/\sqrt2$ and $\lvert\Psi^\pm\rangle = (\lvert 01\rangle \pm \lvert 10\rangle)/\sqrt2$ | [10](notebooks/10_Bell_States.ipynb) |
| binary encoding | an encoding that writes the value $m$ as a binary number; it needs $\lceil\log_2 N\rceil$ bits ($\log_2 N$ rounded up) for $N$ values | [03](notebooks/03_Encodings.ipynb) |
| bitstring | the combined value of a register, written with bit 0 on the right | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| Bloch sphere | the unit sphere on which $\cos\frac{\vartheta}{2}\lvert 0\rangle + e^{i\varphi}\sin\frac{\vartheta}{2}\lvert 1\rangle$ is the point with polar angle $\vartheta$ and azimuth $\varphi$; $\lvert 0\rangle$ at $+z$, $\lvert 1\rangle$ at $-z$, $\lvert +\rangle$ at $+x$, $\lvert -\rangle$ at $-x$, $\lvert {+i}\rangle$ at $+y$, $\lvert {-i}\rangle$ at $-y$; orthogonal states are opposite points | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| Bloch vector | $\mathbf r = (\langle X\rangle, \langle Y\rangle, \langle Z\rangle)$ of one qubit; it equals the state's point $(\sin\vartheta\cos\varphi, \sin\vartheta\sin\varphi, \cos\vartheta)$ on the Bloch sphere and has length 1 | [10](notebooks/10_Bell_States.ipynb) |
| Born rule | a Z-basis measurement gives 0 with probability $\lvert\alpha\rvert^2$ and 1 with probability $\lvert\beta\rvert^2$, and leaves the measured basis state; for several qubits, bitstring $x$ is measured with probability $\lvert c_x\rvert^2$, the squared modulus of its amplitude | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| bra | $\langle v\rvert$, the transpose of the ket $\lvert v\rangle$ (real vectors; Notebook 04 adds complex conjugation) | [01](notebooks/01_One_Bit_Operators.ipynb) |
| calibration | IBM's regular measuring and adjusting of each qubit, which changes the hardware error rates from day to day | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| change of basis | applying $V_s^\dagger$ before a Z-basis measurement, so that it measures in the basis $\{\lvert s\rangle, \lvert s_\perp\rangle\}$ | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| circuit | a list of operations applied to a register in order | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| circuit parameter | a named placeholder (`Parameter`) in a circuit, given a number only when the circuit runs | [07](notebooks/07_Rotations.ipynb) |
| classical mixture | preparing one of several states chosen at random with fixed probabilities; its expectation values are the weighted averages | [10](notebooks/10_Bell_States.ipynb) |
| commute | two operators commute when $AB = BA$; operators on different bits always do | [02](notebooks/02_Reversible_Logic.ipynb) |
| commuting observables | Hermitian operators with $AB = BA$ (commute is defined in Notebook 02); they share eigenvectors, so one measurement gives both | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| completeness | the two projectors add up to the identity, $n + \bar n = I$, because every bit is either 0 or 1 | [01](notebooks/01_One_Bit_Operators.ipynb) |
| conjugate transpose $M^\dagger$ | the transpose with every entry conjugated; reverses products, $(AB)^\dagger = B^\dagger A^\dagger$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| control, target | the bit that decides, and the bit that is changed, in a controlled gate | [02](notebooks/02_Reversible_Logic.ipynb) |
| controlled-NOT (CX) | flips the target when the control is 1: $\bar n_c + n_c X_t$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| correlator | the expectation value of the same Pauli operator on both qubits, such as $\langle Z_1Z_0\rangle$ | [10](notebooks/10_Bell_States.ipynb) |
| counts | how many shots returned each bitstring | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| creation operator $a^\dagger$ | sets a bit: $a^\dagger\lvert 0\rangle = \lvert 1\rangle$, $a^\dagger\lvert 1\rangle = 0$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| decoding | finding the value a bitstring stands for | [03](notebooks/03_Encodings.ipynb) |
| diagonal Hamiltonian | a Hamiltonian with a diagonal matrix; every bitstring is an eigenvector, with its cost as eigenvalue | [08](notebooks/08_Pauli_Sums.ipynb) |
| encoding | a rule that assigns each value of a problem a bitstring | [03](notebooks/03_Encodings.ipynb) |
| entangled, entangled state | a two-qubit state that is not a product state; for a classical mixture, one that is not a mixture of product states | [10](notebooks/10_Bell_States.ipynb) |
| entanglement witness | a quantity from measurements, here $S = \lvert\langle ZZ\rangle\rvert + \lvert\langle XX\rangle\rvert + \lvert\langle YY\rangle\rvert$, that is at most 1 for every product state and every mixture of them | [10](notebooks/10_Bell_States.ipynb) |
| error mitigation, readout-error mitigation | processing that corrects measured values for known hardware errors; readout-error mitigation corrects for misread 0s and 1s | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| Estimator | the primitive that takes a circuit without measurements and an observable, and returns `evs` and `stds` | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| expectation value $\langle O\rangle$ | $\langle\psi\vert O\vert\psi\rangle = \sum_o o\,P(o)$, the average result over many shots | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| fermion | a particle, such as an electron, proton, or neutron, for which no two identical ones share an orbital and exchanging two flips the sign of the state | [11](notebooks/11_Fermions.ipynb) |
| fermion operators $c_p^\dagger$, $c_p$ | the operators that add ($c_p^\dagger$) or remove ($c_p$) a fermion in orbital $p$, with the sign change that exchanging two fermions requires: $c_q^\dagger c_p^\dagger = -c_p^\dagger c_q^\dagger$ for $p \ne q$ | [11](notebooks/11_Fermions.ipynb) |
| gate | one operation in a circuit | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| global phase | a factor $e^{i\gamma}$ on the whole state; never measurable | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| Gray code | an encoding in which the codes of neighboring values $m$ and $m+1$ differ in exactly one bit; computed as $g = b \oplus (b \gg 1)$ from the binary form $b$, where $b \gg 1$ is $b$ shifted one place to the right | [03](notebooks/03_Encodings.ipynb) |
| ground state | the eigenvector of a Hamiltonian with the lowest eigenvalue | [08](notebooks/08_Pauli_Sums.ipynb) |
| ground-state energy | the lowest eigenvalue of a Hamiltonian, the energy or cost of its ground state | [08](notebooks/08_Pauli_Sums.ipynb) |
| Hadamard $H$ | $(X + Z)/\sqrt2$; $H\lvert 0\rangle = \lvert +\rangle$, $H\lvert 1\rangle = \lvert -\rangle$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| Hamiltonian | a Hermitian operator whose eigenvalues are the energies or costs of a problem | [08](notebooks/08_Pauli_Sums.ipynb) |
| Hamming distance | the number of positions in which two bitstrings differ | [03](notebooks/03_Encodings.ipynb) |
| Hamming weight | the number of 1s in a bitstring | [03](notebooks/03_Encodings.ipynb) |
| Hermitian | equal to its own conjugate transpose; its Pauli coefficients are real | [08](notebooks/08_Pauli_Sums.ipynb) |
| hopping operator | $a_0^\dagger a_1 + a_1^\dagger a_0 = \tfrac12(X_0X_1 + Y_0Y_1)$, which moves a 1 between two bits | [08](notebooks/08_Pauli_Sums.ipynb) |
| hopping term | $a_j^\dagger a_k$: clears bit $k$ and sets bit $j$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| inner product (complex vectors) | $\langle\phi\vert\psi\rangle = \sum_k \overline{\phi_k}\psi_k$: conjugate each entry of $\lvert\phi\rangle$, multiply it by the matching entry of $\lvert\psi\rangle$, and add; the result is a complex number | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| inner product (real vectors) | $\langle u \vert v\rangle$, a row times a column: a number | [01](notebooks/01_One_Bit_Operators.ipynb) |
| interference | the adding of amplitudes from different parts of a state to the same outcome, before squaring; they can cancel or reinforce | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| ISA circuit | the transpiled circuit (instruction set architecture) | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| job | one submission of PUBs to a primitive | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| Jordan-Wigner transformation | $c_p = Z_0\cdots Z_{p-1}\,a_p$: a way to write fermion operators on qubits | [11](notebooks/11_Fermions.ipynb) |
| ket | the notation $\lvert\;\rangle$ for a column vector, labeled by what is inside | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| label (of a Pauli string) | Qiskit's text form of a Pauli string, one letter per qubit, with the rightmost letter acting on qubit 0; also called Qiskit Pauli label | [08](notebooks/08_Pauli_Sums.ipynb) |
| layout | the transpiler's record of which physical qubit plays each circuit qubit | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| matrix exponential | $e^M = \sum_k M^k/k!$, the exponential power series applied to a square matrix | [07](notebooks/07_Rotations.ipynb) |
| measurement | reads a qubit into a classical bit, 0 or 1 | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| measurement basis | a pair of orthogonal states $\{\lvert s\rangle, \lvert s_\perp\rangle\}$ that a measurement tells apart, returning 0 and 1 | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| mixed-product rule | the product of two tensor products is the tensor product of the factor-by-factor products, $(A \otimes B)(C \otimes D) = AC \otimes BD$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| $\bar n$ | the projector onto $\lvert 0\rangle$: $a\,a^\dagger = \lvert 0\rangle\langle 0\rvert$, with $\bar n\lvert x\rangle = (1-x)\lvert x\rangle$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| neighbor step $E_m$ | the reversible operation that exchanges the values $m$ and $m+1$ and leaves the others alone | [03](notebooks/03_Encodings.ipynb) |
| normalization | $\lvert\alpha\rvert^2 + \lvert\beta\rvert^2 = 1$, equivalently $\langle\psi\vert\psi\rangle = 1$; for several qubits $\sum_x \lvert c_x\rvert^2 = 1$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| number operator | $n = a^\dagger a = \lvert 1\rangle\langle 1\rvert$, with $n\lvert x\rangle = x\lvert x\rangle$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| observable | a Hermitian operator that is measured; each shot returns one of its eigenvalues | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| occupation-number state | the bitstring $\lvert x_{N-1}\cdots x_0\rangle$ that lists which orbitals are occupied | [11](notebooks/11_Fermions.ipynb) |
| operator | a square matrix that acts on state vectors; $2^n \times 2^n$ for $n$ bits | [01](notebooks/01_One_Bit_Operators.ipynb) |
| oracle $U_f$ | $(x, y) \to (x, y \oplus f(x))$, the reversible form of a function $f$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| orbital | one of the single-particle states a particle can occupy | [11](notebooks/11_Fermions.ipynb) |
| orthogonal, orthogonal states | states with $\langle\phi\vert\psi\rangle = 0$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| orthogonal state $\lvert s_\perp\rangle$ | for $\lvert s\rangle = \alpha\lvert 0\rangle + \beta\lvert 1\rangle$, the state $-\bar\beta\lvert 0\rangle + \bar\alpha\lvert 1\rangle$; the opposite point on the Bloch sphere | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| orthonormal | orthogonal and each normalized, as $\lvert s\rangle$ and $\lvert s_\perp\rangle$ are | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| outer product | $\lvert u\rangle\langle v\rvert$, a column times a row: an operator that turns $\lvert v\rangle$ into $\lvert u\rangle$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| overlap | $\lvert\langle\phi\vert\psi\rangle\rvert^2$, the probability of the result for $\lvert\phi\rangle$ in a measurement that tells $\lvert\phi\rangle$ from its orthogonal states | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| parameter sweep | running one circuit at many parameter values; the PUB is `(circuit, values)` with one row of `values` per point | [07](notebooks/07_Rotations.ipynb) |
| parity | the XOR of the bits of a bitstring: 0 for an even number of 1s, 1 for an odd number | [07](notebooks/07_Rotations.ipynb) |
| pass manager | the sequence of transpiling steps prepared for one backend | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| Pauli decomposition | an operator $M$ written as a sum of Pauli strings with coefficients, $M = \sum_P c_P P$, where $c_P = \mathrm{tr}(PM)/2^n$ for $n$ qubits | [08](notebooks/08_Pauli_Sums.ipynb) |
| Pauli operators | $X$, $Z$, and (from Notebook 04) $Y$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| Pauli string | a tensor product with one of $I$, $X$, $Y$, $Z$ on each qubit | [08](notebooks/08_Pauli_Sums.ipynb) |
| Pauli X | $X = a + a^\dagger$, the NOT operator | [01](notebooks/01_One_Bit_Operators.ipynb) |
| Pauli $Y$ | the third Pauli operator: it flips the bit, like $X$, and multiplies the result by $i$ or $-i$; $Y = i(a^\dagger - a)$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| Pauli Z | $Z = \bar n - n = I - 2n$; eigenvalue $+1$ on $\lvert 0\rangle$ and $-1$ on $\lvert 1\rangle$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| penalty | a function of the bits that is 0 on valid bitstrings and positive on invalid ones | [03](notebooks/03_Encodings.ipynb) |
| permutation matrix | a square 0/1 matrix with one 1 in every row and column | [02](notebooks/02_Reversible_Logic.ipynb) |
| phase choice (for $\lvert s_\perp\rangle$) | the freedom to use $e^{i\chi}\lvert s_\perp\rangle$ in place of $\lvert s_\perp\rangle$; in the construction it gives the family $U_\chi$ (for $\lvert 0\rangle \to \lvert +\rangle$, $\chi = 0$ gives $HZ$ and $\chi = \pi$ gives $H$) | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| phase gate $P(\varphi)$ | $\bar n + e^{i\varphi}n$; $S = P(\pi/2)$, $S^\dagger = P(-\pi/2)$, $Z = P(\pi)$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| physical qubit | one of the actual qubits on the chip, with its own number | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| pivot | in the circuit for a neighbor step, the lowest bit in which the two codes differ | [03](notebooks/03_Encodings.ipynb) |
| plus and minus states $\lvert\pm\rangle$, $\lvert\pm i\rangle$ | the equal superpositions of $\lvert 0\rangle$ and $\lvert 1\rangle$ with relative phase $\pm 1$ or $\pm i$: $(\lvert 0\rangle \pm \lvert 1\rangle)/\sqrt2$ and $(\lvert 0\rangle \pm i\lvert 1\rangle)/\sqrt2$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| precision | the target standard error given to the Estimator; on hardware it sets the number of shots | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| preparation operator $V_s$ | $\lvert s\rangle\langle 0\rvert + \lvert s_\perp\rangle\langle 1\rvert$; prepares $\lvert s\rangle$ from $\lvert 0\rangle$, and $V_s^\dagger$ undoes it | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| primitive | the Qiskit object that runs ISA circuits and returns results | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| product state | a two-qubit state that can be written as $\lvert\psi_1\rangle\otimes\lvert\psi_0\rangle$ | [10](notebooks/10_Bell_States.ipynb) |
| projector | an operator that gives the same result applied twice as applied once, $P^2 = P$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| PUB | primitive unified bloc: a tuple whose first element is the ISA circuit to run | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| qubit | the device that stores one bit's state; in Notebooks 00 to 03 it holds only $\lvert 0\rangle$ or $\lvert 1\rangle$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| qubit-wise commuting | two Pauli strings whose letters on every qubit are equal or include $I$; one circuit measures both | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| readout error | a wrong measured bit on hardware; a 1 is misread as 0 more often than a 0 as 1 | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| register | a group of bits or qubits numbered 0, 1, 2, ... | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| relative phase | the phase of $\beta$ compared with the phase of $\alpha$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| reversible, reversible function | a function on bitstrings in which every output comes from exactly one input | [02](notebooks/02_Reversible_Logic.ipynb) |
| rotation gate $R_P(\theta)$ | $e^{-i\theta P/2} = \cos(\theta/2) I - i\sin(\theta/2) P$ for a Pauli operator $P$; turns the Bloch sphere by $\theta$ about the axis of $P$ | [07](notebooks/07_Rotations.ipynb) |
| $R_x$, $R_y$, $R_z$ | the rotation gates about the $x$, $y$, and $z$ axes | [07](notebooks/07_Rotations.ipynb) |
| $R_{zz}(\theta)$ | $e^{-i\theta Z_1Z_0/2}$: phase $e^{-i\theta/2}$ on even-parity bitstrings and $e^{+i\theta/2}$ on odd ones | [07](notebooks/07_Rotations.ipynb) |
| Sampler | the primitive that returns counts of measured bitstrings | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| scatter | the typical random variation of a fraction $p$ from $N$ shots, about $\sqrt{p(1-p)/N}$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| scatter rule | within twice the scatter: most runs (about 19 in 20); two to three times: chance now and then; more than three times: very unlikely to be chance (about 3 runs in 1000), so treated as a real effect | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| set, clear | set: change a bit from 0 to 1; clear: change a bit from 1 to 0 | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| shot | one run of a circuit through its measurement | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| sign rule | $c_p^\dagger$ multiplies by $-1$ once for each occupied orbital below $p$ | [11](notebooks/11_Fermions.ipynb) |
| simulator | a program that calculates what an error-free quantum computer would return | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| `SparsePauliOp` | Qiskit's weighted sum of Pauli strings | [08](notebooks/08_Pauli_Sums.ipynb) |
| square root of NOT, $\sqrt{X}$ (SX) | $\frac{1+i}{2}I + \frac{1-i}{2}X$; applied twice it gives $X$ | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| standard error | the typical distance between an average of $N$ shots and the exact value: $\sqrt{\mathrm{variance}/N}$; for a Pauli, $\sqrt{(1-\langle P\rangle^2)/N}$ | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| statevector | Qiskit's exact list of a circuit's amplitudes, calculated without shots | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| superposition | a state with more than one nonzero amplitude | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| SWAP | exchanges two bits: $\bar n_0\bar n_1 + n_0 n_1 + a_1^\dagger a_0 + a_0^\dagger a_1$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| target | in code, one backend in use, bundled with its Sampler, Estimator, and `wait` method | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| tensor product | $u \otimes v$: each entry of $u$ replaced by that entry times all of $v$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| tensor product of operators | $A \otimes B$: each entry of $A$ replaced by that entry times $B$; acts factor by factor | [02](notebooks/02_Reversible_Logic.ipynb) |
| Toffoli gate (CCX) | flips the target when both controls are 1: $I - n_0 n_1 + n_0 n_1 X_2$ | [02](notebooks/02_Reversible_Logic.ipynb) |
| transpile | rewrite a circuit using only one backend's gates and connections | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| two-state construction | the gate that takes a start state $\lvert\psi\rangle$ to a goal state $\lvert\phi\rangle$ and $\lvert\psi_\perp\rangle$ to $\lvert\phi_\perp\rangle$, $U = \lvert\phi\rangle\langle\psi\rvert + \lvert\phi_\perp\rangle\langle\psi_\perp\rvert$; it is unitary, and every unitary gate with $U\lvert\psi\rangle = \lvert\phi\rangle$ is a member $U_\chi$ of the phase-choice family, up to a global phase | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| unary (one-hot) encoding | an encoding with one bit for each of the $N$ values, in which only bit $m$ is set for the value $m$ | [03](notebooks/03_Encodings.ipynb) |
| uncomputation | running steps again in reverse to return scratch bits to 0 | [02](notebooks/02_Reversible_Logic.ipynb) |
| unitary operator | a matrix with $U^\dagger U = I$, equivalently with normalized, mutually orthogonal columns; every gate is one, and $U^\dagger$ undoes it | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| `UnitaryGate` | Qiskit's gate built from any unitary matrix; the transpiler decomposes it into native gates | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| valid, invalid (bitstring) | a bitstring that does, or does not, stand for a value | [03](notebooks/03_Encodings.ipynb) |
| X basis | $\{\lvert +\rangle, \lvert -\rangle\}$; measured by $H$, then a Z-basis measurement | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| XOR, $\oplus$ | $x \oplus y = 1$ when exactly one of $x$, $y$ is 1 | [02](notebooks/02_Reversible_Logic.ipynb) |
| Y basis | $\{\lvert {+i}\rangle, \lvert {-i}\rangle\}$; measured by $S^\dagger$, then $H$, then a Z-basis measurement | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| Z string | the product $Z_0\cdots Z_{p-1}$ attached to orbital $p$ | [11](notebooks/11_Fermions.ipynb) |
| Z-basis measurement | the measurement of Notebook 00; it reports which eigenvector of $Z$ a qubit is in | [01](notebooks/01_One_Bit_Operators.ipynb) |

## Glossary of symbols

This table gives the notation that every unit of the course uses. Each later unit README lists the symbols that its own unit adds, and a symbol that a later notebook defines for its own use says so where it appears. Read the table as a reference: you do not need to study it before Notebook 00. The rows are in the order Latin letters, Greek letters, subscripts, and then operators and brackets. A Units entry of 1 means a pure number with no units, and n/a means an operator, a state, or a label, which has no units.

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $a^\dagger$, $a$ | creation (sets a bit from 0 to 1) and annihilation (clears a bit from 1 to 0) of a bit, with no sign rule; $a_p$ is the operator on bit $p$ | n/a | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $b$, $g$ | the binary form of a value $m$, and its Gray code $g = b \oplus (b \gg 1)$, where $b \gg 1$ is $b$ shifted one place to the right | n/a | [03](notebooks/03_Encodings.ipynb) |
| $C(x)$ | a cost function of the bits $x$ | 1 | [08](notebooks/08_Pauli_Sums.ipynb) |
| $c_p^\dagger$, $c_p$ | fermion creation and annihilation operators for orbital $p$, in every unit (Jordan-Wigner: $Z$ on qubits $0$ to $p-1$, then $a_p$ or $a_p^\dagger$ on qubit $p$); $a_p$ always means the bit operator | n/a | [11](notebooks/11_Fermions.ipynb) |
| $E_0$, $E(\boldsymbol\theta)$ | the ground-state energy (the lowest eigenvalue of $\mathcal H$) and the energy $\langle\psi(\boldsymbol\theta)\vert\mathcal H\vert\psi(\boldsymbol\theta)\rangle$ of a trial state with parameter vector $\boldsymbol\theta$ | 1 in this unit | [08](notebooks/08_Pauli_Sums.ipynb), [Unit 2 VQE](../02-Assembling/notebooks/vqa.ipynb) |
| $E_m$ | the neighbor step: the reversible operation that exchanges the values $m$ and $m+1$ and leaves the others alone | n/a | [03](notebooks/03_Encodings.ipynb) |
| $h_{\text{qubit}}$, $h_{\text{fermion}}$ | the qubit hopping energy $(X_0X_2 + Y_0Y_2)/2$ and the fermion hopping energy $(X_0Z_1X_2 + Y_0Z_1Y_2)/2$ of the Notebook 11 experiment | n/a | [11](notebooks/11_Fermions.ipynb) |
| $H$, $S$, $P(\varphi)$ | the Hadamard gate, the $S$ gate, and the phase gate; a bare $H$ is always the Hadamard gate, and in Notebook 10 $S$ is also the entanglement witness (see that row) | n/a | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\mathcal H$, $H_{\text{penalty}}$, $H_C$, $H_M$ | a general Hamiltonian is $\mathcal H$ in every unit; a specific one carries a subscript (penalty, cost $H_C$, mixer $H_M$) | n/a | [08](notebooks/08_Pauli_Sums.ipynb) |
| $K$ | the hopping operator $a_0^\dagger a_1 + a_1^\dagger a_0 = \tfrac12(X_0X_1 + Y_0Y_1)$, which moves a 1 between two bits | n/a | [08](notebooks/08_Pauli_Sums.ipynb) |
| $m$ | a value to be stored in bits, from 0 to $N - 1$ | 1 | [03](notebooks/03_Encodings.ipynb) |
| $M = \sum_P c_P\,P$ | an operator written as a sum of Pauli strings $P$ with coefficients $c_P$; the same $c_P$, $P$ appear in every unit (not $c_k$, $P_k$) | n/a | [08](notebooks/08_Pauli_Sums.ipynb) |
| $N$, $N_{\text{shots}}$ | the number of shots; written $N_{\text{shots}}$ where $N$ also means a number of values or gates (Notebook 03, the deuteron notebook, and the zero-noise extrapolation notebook); in Notebook 11, $N$ is the number of orbitals | 1 | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $n$ (a count) | the number of bits or qubits in a register, as in "$n$ bits", $2^n$, $4^n$, and $x_{n-1}$ | 1 | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $n = a^\dagger a$, $\bar n = a a^\dagger$ | the projectors onto $\lvert 1\rangle$ and onto $\lvert 0\rangle$ | n/a | [01](notebooks/01_One_Bit_Operators.ipynb) |
| $O$, $o$ | an observable, and an eigenvalue $o$ of $O$ | n/a, 1 | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| $\mathbf r$, $\mathbf r_1$, $\mathbf r_0$, $r_{1x}$ | the Bloch vector $(\langle X\rangle, \langle Y\rangle, \langle Z\rangle)$ of one qubit; $\mathbf r_1$ and $\mathbf r_0$ are those of qubit 1 and qubit 0, and $r_{1x}$ is the $x$ component of $\mathbf r_1$ | 1 | [10](notebooks/10_Bell_States.ipynb) |
| $R_P(\theta)$, $R_x$, $R_y$, $R_z$, $R_{zz}$ | the rotation $e^{-i\theta P/2}$ about the axis of the Pauli operator $P$, written with a lowercase axis in every unit; $\theta$ is the gate angle | rad ($\theta$) | [07](notebooks/07_Rotations.ipynb) |
| $S$ (Notebook 10) | the entanglement witness $\lvert\langle ZZ\rangle\rvert + \lvert\langle XX\rangle\rvert + \lvert\langle YY\rangle\rvert$; in every other notebook $S$ is the $S$ gate | 1 | [10](notebooks/10_Bell_States.ipynb) |
| $U_f$ | the oracle of a function $f$: $(x, y) \to (x, y \oplus f(x))$ | n/a | [02](notebooks/02_Reversible_Logic.ipynb) |
| $U_\chi$ | the family of gates that take $\lvert\psi\rangle$ to $\lvert\phi\rangle$, one for each phase choice $\chi$ | n/a | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| `u3(theta, phi, lam)` | the general one-qubit gate of the transpiler's printouts; the angles keep their Qiskit code names, so in this unit $\lambda$ means only the penalty weight | rad (angles) | [01](notebooks/01_One_Bit_Operators.ipynb), [07](notebooks/07_Rotations.ipynb) |
| `u2(phi, lam)` | the gate `u3` with `theta` fixed at $\pi/2$ | rad (angles) | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| $V_s$ | the preparation operator $\lvert s\rangle\langle 0\rvert + \lvert s_\perp\rangle\langle 1\rvert$ of the state $\lvert s\rangle$ | n/a | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| $w$ (Notebook 03) | the Hamming weight of a bitstring, in the one-hot penalty $(w - 1)^2$ | 1 | [03](notebooks/03_Encodings.ipynb) |
| $w$, $w_k$ (Notebook 08) | the list of option costs $w = (3, 1, 2)$, and the cost $w_k$ of option $k$ | 1 | [08](notebooks/08_Pauli_Sums.ipynb) |
| $x_p$ | the occupation of orbital $p$, 0 or 1, the same as bit $p$ of a bitstring; an occupation state of $N$ orbitals is written $\lvert x_{N-1}\cdots x_0\rangle$ with orbital 0 on the right | 1 | [11](notebooks/11_Fermions.ipynb) |
| `"ZI"` | a Qiskit Pauli label; the rightmost letter acts on qubit 0, so `"ZI"` is $Z_1$ | n/a | [08](notebooks/08_Pauli_Sums.ipynb) |
| $\alpha$, $\beta$ | the complex amplitudes of $\lvert 0\rangle$ and $\lvert 1\rangle$ in a one-qubit state; $c_x$ is the amplitude of $\lvert x\rangle$ in a state on several qubits | 1 | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\gamma$ | the angle of a global phase $e^{i\gamma}$; Unit 1 only (Units 2 and 3 use $\gamma$ for the QAOA cost angle, Unit 4 for other quantities, each defined where it appears) | rad | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\delta$ | the angle between two states, $\cos\delta = \lvert\langle\phi\vert\psi\rangle\rvert$ | rad | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\delta_{pq}$ | 1 when $p = q$ and 0 otherwise | 1 | [11](notebooks/11_Fermions.ipynb) |
| $\vartheta$, $\varphi$ | the polar and azimuthal angles of a state on the Bloch sphere, $\cos\tfrac{\vartheta}{2}\lvert 0\rangle + e^{i\varphi}\sin\tfrac{\vartheta}{2}\lvert 1\rangle$; $\varphi$ is also the phase in $P(\varphi)$ | rad | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\lambda$ | the penalty weight in front of a constraint term of a cost function; in Units 1 to 3 the only meaning of $\lambda$ | 1 | [08](notebooks/08_Pauli_Sums.ipynb) |
| $\sigma_S$, $\sigma_E$, $\sigma_a$, $\sigma_b$ | the standard errors of a Sampler result and an Estimator result (Notebook 09, Exercises), and of two independent estimates that are averaged (Notebook 10) | 1 | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| $\chi$ | $e^{i\chi}$ is the free phase of $\lvert s_\perp\rangle$ | rad | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| $A_k$ | the one-bit operator $A$ acting on bit $k$, with the identity on every other bit; a subscript on an operator is the number of the bit or qubit it acts on | n/a | [02](notebooks/02_Reversible_Logic.ipynb) |
| $\lvert 0\rangle$, $\lvert 1\rangle$ | the two basis states of one bit, the column vectors $(1,0)^T$ and $(0,1)^T$ | n/a | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $\lvert x_{n-1}\cdots x_1x_0\rangle$ | a bitstring of $n$ bits, written with bit 0 on the right, the order Qiskit prints; qubit $k$ is bit $k$ (little-endian) in every unit | n/a | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $\lvert\psi\rangle$, $\lvert\phi\rangle$ | general states of one qubit or of a register; in Notebook 05, $\lvert\psi\rangle$ is the start state and $\lvert\phi\rangle$ the goal state | n/a | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\lvert s\rangle$, $\lvert s_\perp\rangle$ | a one-qubit state $\alpha\lvert 0\rangle + \beta\lvert 1\rangle$ and its orthogonal state $-\bar\beta\lvert 0\rangle + \bar\alpha\lvert 1\rangle$ | n/a | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| $\lvert\Phi^\pm\rangle$, $\lvert\Psi^\pm\rangle$ | the four Bell states | n/a | [10](notebooks/10_Bell_States.ipynb) |
| $A_1 \otimes A_0$ | the matrix of a two-bit operator; the left factor acts on bit 1, matching the bit order | n/a | [02](notebooks/02_Reversible_Logic.ipynb) |
| $x \oplus y$ | XOR of two bits | 1 | [02](notebooks/02_Reversible_Logic.ipynb) |
| $x \wedge y$, $x \vee y$, $\lnot x$ | AND, OR, and NOT of bits; for a bit, $\lnot x = 1 - x$ | 1 | [02](notebooks/02_Reversible_Logic.ipynb) |
| $\bar z$ | the complex conjugate of a number $z$ (also $\bar\alpha$, $\bar c$) | same as $z$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $M^\dagger$ | the conjugate transpose of a matrix $M$; for $a$ it gives $a^\dagger$, which is where the name comes from | n/a | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\langle\phi\vert\psi\rangle$ | the inner product, with the complex conjugate on the left vector | 1 | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\langle O\rangle$ | the expectation value of the operator $O$, $\langle O\rangle = \sum_o o\,P(o)$ | 1 | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |

Some symbols are read by context. A bar on a number or amplitude ($\bar z$, $\bar\alpha$) is the complex conjugate. A bar on the operator $n$ ($\bar n = a a^\dagger$) is a projector. A bar on a list of data values (the fit in the zero-noise extrapolation notebook) is their mean. These three uses are unrelated, and the star in $T_2^*$ is part of a name, not a conjugate. The letter $P$ is a Pauli string when it has no argument, the phase gate in $P(\varphi)$, and a probability in $P(0)$ or $P(\text{success})$. The letter $S$ is the entanglement witness in Notebook 10 and the $S$ gate everywhere else. The letter $w$ is the Hamming weight in Notebook 03 and the list of option costs in Notebook 08. The letter $n$ is the number operator when it acts on a state, and a count of bits or qubits in expressions such as "$n$ bits", $2^n$, and $x_{n-1}$. In the tensor-product section of Notebook 00, $u$, $v$, and $w$ are any three vectors. In Notebook 10, $u_j$ and $v_k$ are the amplitudes of the two one-qubit factors of a product state.

The letters $\theta$, $\gamma$, $\beta$, and $\lambda$ are reused for different quantities in later units, each defined where it is used. The letter $\theta$ is the Grover angle ($\sin\theta=\sqrt{M/N}$) and, in turns rather than radians, the phase estimated by phase estimation. The letters $\gamma$ and $\beta$ are the QAOA angles. The letter $\gamma$ is also a damping probability in the noise-model notebook and the half-width of the Lorentzian curve in the benchmarking notebook. The letter $\lambda$ is the noise factor in the zero-noise extrapolation notebook and the dephasing probability in the noise-model notebook. The letter $M$ is a Pauli sum ($M=\sum_P c_P P$) here and the number of marked items in Grover's algorithm.
