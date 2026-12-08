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

- Python, including NumPy arrays and functions;
- linear algebra: vectors, matrices, matrix products, transpose, inverse,
  determinant, trace, eigenvalues and eigenvectors;
- complex numbers: real and imaginary parts, the complex conjugate
  $\bar z$, the modulus $|z|$, and Euler's formula
  $e^{i\varphi} = \cos\varphi + i\sin\varphi$;
- calculus: the power series of $e^x$, $\cos x$ and $\sin x$ (used once, in
  Notebook 07);
- Boolean logic: NOT, AND, OR, XOR, and binary numbers;
- probability: probability, mean, variance, and standard deviation.

No physics is assumed. Every quantum term is defined before it is used, in
the notebook listed in [Where each term is defined](#where-each-term-is-defined).
Gate names that first appear in the transpiler's printouts, such as `u3`,
`rz` and `sx`, get a one-line description where they appear and a full
definition in Notebook 07.

If any item above is rusty, three quick checks:

1. What is the product of the matrix $\begin{pmatrix}0&1\\1&0\end{pmatrix}$ and
   the vector $\begin{pmatrix}1\\0\end{pmatrix}$?
2. What is $|e^{i\pi/4}|$, and what is the complex conjugate of $e^{i\pi/4}$?
3. What is $1 \oplus 1$ (XOR)?

Answers: $\begin{pmatrix}0\\1\end{pmatrix}$; $1$ and $e^{-i\pi/4}$; $0$.

## The recipe

Every notebook in this course, from single bits here to the molecules in
Unit 3, follows the same four steps.

| Step | What you decide | Qiskit pieces |
|---|---|---|
| Encoding | Which qubit states stand for the objects in the problem, and the circuit that prepares the starting state | `QuantumCircuit` and its gates |
| Operator | What is applied to that state, and what is measured | gates; from Notebook 08 on, `SparsePauliOp` |
| Execution | Running the circuit on the simulator or on hardware | transpile, PUB, primitive (`Sampler` or `Estimator`), job (defined in Notebook 00; `Estimator` in Notebook 09) |
| Analysis | Turning the raw results into an answer and checking it against theory | counts, expectation values, standard errors |

Notebook 00 introduces the Execution steps and the counts-based Analysis.
Notebook 07 adds parameter sweeps, Notebook 09 adds the Estimator, layouts,
expectation values and standard errors, and Notebook 10 adds several
observables per PUB; after that the steps are reused unchanged. In some problems the Operator step comes before the
Encoding step, because how you store the problem in qubits depends on the
operator. The hydrogen-molecule notebook in Unit 3 is one such case.

## The notebooks

Work through them in order. Each one builds on the ones listed in its last
column, which lists the notebooks whose results it uses directly; each also
assumes everything those notebooks build on.

| # | Notebook | After it you can | Builds on |
|---|---|---|---|
| 00 | [Bits and basis states](notebooks/00_Bits_and_Basis_States.ipynb) | write a bitstring as a vector, set and clear bits with $a^\dagger$ and $a$, and run a circuit | prerequisites |
| 01 | [One-bit operators](notebooks/01_One_Bit_Operators.ipynb) | derive $n$, $\bar n$, $I$, $X$ and $Z$ from $a^\dagger$ and $a$ | 00 |
| 02 | [Reversible logic](notebooks/02_Reversible_Logic.ipynb) | build CX, SWAP and CCX from the same parts and compute any Boolean function reversibly | 01 |
| 03 | [Encodings](notebooks/03_Encodings.ipynb) | store a number or a choice in binary, Gray or one-hot form and compare the costs | 00 to 02 |
| 04 | [Amplitudes and phase](notebooks/04_Amplitudes_and_Phase.ipynb) | compute measurement probabilities from amplitudes and explain what phase changes | 00 to 02 |
| 05 | [An operator from two states](notebooks/05_Rotation_From_Outer_Product.ipynb) | build a gate that takes any start state to any goal state | 01, 02, 04 |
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

Open each notebook from its own folder (`01-Building-Blocks/notebooks`); this
is the default in Jupyter and VS Code. The helper file
`scripts/_runtime.py` decides where circuits run, as
[Simulator or hardware](#simulator-or-hardware) describes.

## Running the scripts

Each notebook has a script with the same number and name in `scripts/`, for
example `scripts/07_Rotations.py`. A script runs only the notebook's
experiment, with the same four steps and the same code, from the command line
and without the explanations. Run it from the `scripts` folder:

```bash
cd 01-Building-Blocks/scripts
uv run python 07_Rotations.py              # Aer simulator only
uv run python 07_Rotations.py --hardware   # also ibm_rensselaer
uv run python 07_Rotations.py --help       # shots, precision, seed, backend, account name
```

The `uv run` prefix uses the pinned environment of the project. If you use
Option C of the root README, write `python` without `uv run`.

`--shots`, `--precision` and `--seed` set the same values as
`shots`, `precision` and `seed` in a notebook's `SETTINGS` cell.

## Simulator or hardware

Every notebook and every script runs only on the noiseless Aer simulator by
default, so it finishes in seconds. Each one has exactly one switch that also
runs it on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `use_hardware=True` in the `SETTINGS` cell near the top. The
  default is `use_hardware=False`.
- Script: add `--hardware`. `--backend NAME` chooses the device and has an
  effect only together with `--hardware`. Without `--hardware`, the script
  prints one line that says it ignores `--backend`, and runs on the simulator.

Each notebook and script also has one constant, `SEED = 1`. Every random
choice on the simulator comes from one generator made from it, so a second
run prints the same numbers. The script option `--seed` changes it. A run on
hardware is never reproducible by seed, because the device adds its own
noise.

`00-Setup-Start-Here/04_test_quantum.py` follows the same rule. You need a
saved IBM token (see `00-Setup-Start-Here`). Hardware jobs wait in a queue; the job
ID is saved as soon as a job is submitted, so you can stop waiting and
retrieve the result later with `00-Setup-Start-Here/05_retrieve_job.py`.
[Use a retrieved result in a notebook](../00-Setup-Start-Here/README.md#use-a-retrieved-result-in-a-notebook)
explains how to show that result in the notebook.

## Notation

This table is the single notation reference for the whole course. Units 2 to 4 follow it, and a symbol that a later notebook defines for its own use says so where it appears.

| Symbol | Meaning | Defined in notebook |
|---|---|---|
| $\lvert 0\rangle$, $\lvert 1\rangle$ | the two basis states of one bit, the column vectors $(1,0)^T$ and $(0,1)^T$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $\lvert x_{n-1}\cdots x_1x_0\rangle$ | a bitstring, written with bit 0 on the **right**, the order Qiskit prints; qubit $k$ is bit $k$ (little-endian) in every unit | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $N$, $N_{\text{shots}}$ | the number of shots; written $N_{\text{shots}}$ where $N$ also means a number of values or gates (Notebook 03, the deuteron and zero-noise extrapolation notebooks) | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $a^\dagger$, $a$ | creation (sets a bit from 0 to 1) and annihilation (clears a bit from 1 to 0) of a **bit**, with no sign rule; $a_p$ is the operator on bit $p$ | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| $A_k$ | the one-bit operator $A$ acting on bit $k$, with the identity on every other bit | [02](notebooks/02_Reversible_Logic.ipynb) |
| $A_1 \otimes A_0$ | the matrix of a two-bit operator; the left factor acts on bit 1, matching the bit order | [02](notebooks/02_Reversible_Logic.ipynb) |
| $n = a^\dagger a$, $\bar n = a a^\dagger$ | the projectors onto $\lvert 1\rangle$ and onto $\lvert 0\rangle$ | [01](notebooks/01_One_Bit_Operators.ipynb) |
| $x \oplus y$ | XOR of two bits | [02](notebooks/02_Reversible_Logic.ipynb) |
| $\alpha$, $\beta$ | the complex amplitudes of $\lvert 0\rangle$ and $\lvert 1\rangle$ in a one-qubit state; $c_x$ is the amplitude of $\lvert x\rangle$ in a state on several qubits | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\bar z$ | the complex conjugate of a number $z$ (also $\bar\alpha$, $\bar c$) | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $M^\dagger$ | the conjugate transpose of a matrix $M$; for $a$ it gives $a^\dagger$, which is where the name comes from | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\langle\phi\vert\psi\rangle$ | the inner product, with the complex conjugate on the left vector | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\vartheta$, $\varphi$ | the polar and azimuthal angles of a state on the Bloch sphere, $\cos\tfrac{\vartheta}{2}\lvert 0\rangle + e^{i\varphi}\sin\tfrac{\vartheta}{2}\lvert 1\rangle$; $\varphi$ is also the phase in $P(\varphi)$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $\gamma$, $\chi$ | $e^{i\gamma}$ is a global phase; $e^{i\chi}$ is the free phase of $\lvert s_\perp\rangle$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb), [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| $H$, $S$, $P(\varphi)$ | the Hadamard gate, the $S$ gate and the phase gate; **bare $H$ is always the Hadamard gate** | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| $R_P(\theta)$, $R_x$, $R_y$, $R_z$, $R_{zz}$ | the rotation $e^{-i\theta P/2}$ about the axis of the Pauli operator $P$, written with a **lowercase** axis in every unit; $\theta$ is the gate angle in radians | [07](notebooks/07_Rotations.ipynb) |
| `u3(theta, phi, lam)`, `u2(phi, lam)` | the general one-qubit gate of the transpiler's printouts, and the same gate with `theta` fixed at $\pi/2$; the angles keep their Qiskit code names, so $\lambda$ means only the penalty weight | [06](notebooks/06_Interference_H_vs_SX.ipynb), [07](notebooks/07_Rotations.ipynb) |
| `"ZI"` | a Qiskit Pauli label; the **rightmost** letter acts on qubit 0, so `"ZI"` is $Z_1$ | [08](notebooks/08_Pauli_Sums.ipynb) |
| $M = \sum_P c_P\,P$ | an operator written as a sum of Pauli strings $P$ with coefficients $c_P$; the same $c_P$, $P$ appear in every unit (not $c_k$, $P_k$) | [08](notebooks/08_Pauli_Sums.ipynb) |
| $\mathcal H$, $H_{\text{penalty}}$, $H_C$, $H_M$ | a general Hamiltonian is $\mathcal H$ in every unit; a specific one carries a subscript (penalty, cost $H_C$, mixer $H_M$) | [08](notebooks/08_Pauli_Sums.ipynb) |
| $E_0$, $E(\boldsymbol\theta)$ | the ground-state energy (the lowest eigenvalue of $\mathcal H$) and the energy $\langle\psi(\boldsymbol\theta)\vert\mathcal H\vert\psi(\boldsymbol\theta)\rangle$ of a trial state with parameter vector $\boldsymbol\theta$ | [08](notebooks/08_Pauli_Sums.ipynb), [Unit 2 VQE](../02-Assembling/notebooks/vqa.ipynb) |
| $C(x)$, $\lambda$ | a cost function of bits and the penalty weight in front of a constraint term | [08](notebooks/08_Pauli_Sums.ipynb) |
| $\langle O\rangle$, $o$ | the expectation value of the operator $O$, and an eigenvalue $o$ of $O$ (so $\langle O\rangle = \sum_o o\,P(o)$) | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| $\lvert\Phi^\pm\rangle$, $\lvert\Psi^\pm\rangle$ | the four Bell states | [10](notebooks/10_Bell_States.ipynb) |
| $c_p^\dagger$, $c_p$ | **fermion** creation and annihilation operators for orbital $p$, in every unit (Jordan-Wigner: $Z$ on qubits $0$ to $p-1$, then $a_p$ or $a_p^\dagger$ on qubit $p$); $a_p$ always means the bit operator | [11](notebooks/11_Fermions.ipynb) |
| $x_p$ | the occupation of orbital $p$, 0 or 1, the same as bit $p$ of a bitstring; an occupation state is written $\lvert x_{n-1}\cdots x_0\rangle$ with orbital 0 on the right | [11](notebooks/11_Fermions.ipynb) |

Three symbols are read by context. A bar on a number or amplitude ($\bar z$, $\bar\alpha$) is the complex conjugate, a bar on the operator $n$ ($\bar n = a a^\dagger$) is a projector, and a bar on a list of data values (the fit in the zero-noise extrapolation notebook) is their mean; none of these has anything to do with the others, and the star in $T_2^*$ is part of a name, not a conjugate. The letter $P$ is a Pauli string when it has no argument, the phase gate in $P(\varphi)$, and a probability in $P(0)$ or $P(\text{success})$. The letters $\theta$, $\gamma$, $\beta$ and $\lambda$ are reused for different quantities in later units, each defined where it is used: $\theta$ is the Grover angle ($\sin\theta=\sqrt{M/N}$) and, in turns rather than radians, the phase estimated by phase estimation; $\gamma$ and $\beta$ are the QAOA angles (and $\gamma$ is a damping probability in the noise-model notebook); $\lambda$ is the noise factor in the zero-noise extrapolation notebook. The letter $M$ is a Pauli sum ($M=\sum_P c_P P$) here and the number of marked items in Grover's algorithm.

## Where each term is defined

Each notebook ends with its own table of term definitions. Use this table to find the notebook that defines a term.

| Term | Notebook that defines it |
|---|---|
| bit, bitstring, register, qubit, basis state, ket | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| tensor product of states, associative | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| creation and annihilation operators | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| circuit, gate, measurement, shot, counts | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| simulator, backend, transpile, ISA circuit, primitive, Sampler, PUB, job | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| target, pass manager, readout error | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| scatter of a measured fraction, and the scatter rule for comparing results | [00](notebooks/00_Bits_and_Basis_States.ipynb) |
| operator, bra, outer product, inner product of real vectors | [01](notebooks/01_One_Bit_Operators.ipynb) |
| number operator, projector, completeness | [01](notebooks/01_One_Bit_Operators.ipynb) |
| Pauli $X$ and $Z$, Z-basis measurement | [01](notebooks/01_One_Bit_Operators.ipynb) |
| tensor product of operators, mixed-product rule, commute, reversible function, permutation matrix | [02](notebooks/02_Reversible_Logic.ipynb) |
| CX (control, target), SWAP, hopping term, CCX (Toffoli) | [02](notebooks/02_Reversible_Logic.ipynb) |
| ancilla, oracle $U_f$, uncomputation | [02](notebooks/02_Reversible_Logic.ipynb) |
| encoding, decoding, binary, Gray, unary (one-hot), neighbor step | [03](notebooks/03_Encodings.ipynb) |
| Hamming weight, Hamming distance, valid and invalid bitstrings, penalty | [03](notebooks/03_Encodings.ipynb) |
| amplitude, superposition, normalization, Born rule (one qubit and several) | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| conjugate transpose, reverse-order rule $(AB)^\dagger = B^\dagger A^\dagger$, complex inner product | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| unitary operator, orthogonal states, overlap, angle between two states | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| Pauli $Y$, Hadamard $H$, $\lvert\pm\rangle$, $\lvert\pm i\rangle$, phase gate $P(\varphi)$, $S$, $S^\dagger$ | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| global phase, relative phase, Bloch sphere, statevector, barrier | [04](notebooks/04_Amplitudes_and_Phase.ipynb) |
| orthogonal state $\lvert s_\perp\rangle$, orthonormal, preparation operator $V_s$, phase choice for $\lvert s_\perp\rangle$, two-state construction, `UnitaryGate` | [05](notebooks/05_Rotation_From_Outer_Product.ipynb) |
| interference, $\sqrt{X}$ (SX), measurement basis, change of basis, X basis, Y basis | [06](notebooks/06_Interference_H_vs_SX.ipynb) |
| matrix exponential, rotation gates $R_x$, $R_y$, $R_z$, $R_{zz}$, parity | [07](notebooks/07_Rotations.ipynb) |
| circuit parameter, parameter sweep | [07](notebooks/07_Rotations.ipynb) |
| Pauli string, Pauli decomposition, Hermitian operator | [08](notebooks/08_Pauli_Sums.ipynb) |
| Hamiltonian, ground state, ground-state energy, diagonal Hamiltonian | [08](notebooks/08_Pauli_Sums.ipynb) |
| observable, expectation value, standard error | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| commuting observables, qubit-wise commuting, anticommute, Estimator, precision | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| physical qubit, layout, error mitigation, readout-error mitigation | [09](notebooks/09_Sampler_vs_Estimator.ipynb) |
| product state, entangled state, Bell states, correlator | [10](notebooks/10_Bell_States.ipynb) |
| Bloch vector, classical mixture, entanglement witness | [10](notebooks/10_Bell_States.ipynb) |
| fermion, orbital, occupation-number state | [11](notebooks/11_Fermions.ipynb) |
| anticommutator, anticommutation relations, Jordan-Wigner transformation, Z string, sign rule | [11](notebooks/11_Fermions.ipynb) |
