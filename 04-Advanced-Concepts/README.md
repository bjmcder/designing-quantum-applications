# Unit 4: Advanced concepts (optional)

By the end of this unit you will be able to measure how long a qubit keeps its state, fit the decay curve, and predict a circuit result from the fitted times. You will also be able to compare ways to reduce the error in a measured result, and to run a variational energy calculation for a small nucleus. The notebooks run on the simulator on your own computer, and each can also run on `ibm_rensselaer`. Units 1 to 3 do not depend on this unit, so you can skip it.

## Before you start

The notebooks assume Unit 1 (in particular the Estimator, expectation values, and Pauli operators) and Python with NumPy. Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols). The `nuclei` notebook also assumes the `deuteron` and `hydrogen-molecule` notebooks in `03-Applications/notebooks`. Each notebook starts with a prerequisites line that links to the earlier notebooks it builds on. The notebooks fit curves with SciPy and explain each fit where it appears. They use the course environment of the [root README setup](../README.md#setup), which installs Qiskit, Qiskit Aer, SciPy, and Matplotlib. To check it, run `uv run 00-Setup-Start-Here/01_check_install.py` from the repository root (with `python` in place of `uv run` for Option C), and make sure that each check line starts with `[OK`.

Three quick checks:

1. What is $\langle Z\rangle$ for the state $|1\rangle$?
2. What is $\langle X\rangle$ for the state $|+\rangle = (|0\rangle + |1\rangle)/\sqrt2$?
3. A signal decays as $e^{-t/\tau}$ with $\tau = 100\,\mu$s. What fraction remains at $t = 100\,\mu$s?

Answers: $-1$, then $+1$, then $e^{-1} \approx 0.37$.

## The notebooks

The notebooks share one layout, the four-step recipe of Unit 1: operator, encoding, execution, analysis. The order below follows the cross references inside the notebooks. A notebook can use only the ones in its last column.

| Order | Notebook | After it you can | Builds on |
|---|---|---|---|
| 1 | [benchmarking](notebooks/benchmarking.ipynb) | measure the three decay times T1, T2\* and T2 of a qubit, and fit each curve | Unit 1 |
| 2 | [noise_model](notebooks/noise_model.ipynb) | turn T1 and T2 into a simulator noise model and check it against the fitted curves | benchmarking |
| 3 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) | compare an idle qubit with and without pulses, and find when more pulses stop helping | benchmarking |
| 4 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) | measure the error of a one-qubit gate from a decay curve | benchmarking |
| 5 | [layer_fidelity](notebooks/layer_fidelity.ipynb) | score a whole chain of qubits with one number | randomized_benchmarking, and noise_model (optional) |
| 6 | [readout_mitigation](notebooks/readout_mitigation.ipynb) | remove measurement bias in two ways and compare their error bars | Unit 1 |
| 7 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) | estimate a noise-free value from runs with added noise, and say when this fails | randomized_benchmarking, readout_mitigation |
| 8 | [nuclei](notebooks/nuclei.ipynb) | find the energy of a small nucleus with a variational solver, and compare qubit mappings and trial circuits | Unit 1 (Notebooks 03 and 11), `deuteron` and `hydrogen-molecule` in Unit 3 |

Notebooks 2 to 4 need only benchmarking, so take them in any order after it. Notebook 5 also uses noise_model for one optional step, and notebook 7 needs notebooks 4 and 6 (the depolarizing error of randomized_benchmarking and the derivation of $\langle Z\rangle=\cos\theta$ in readout_mitigation). Notebooks 6 and 8 cite no other Unit 4 notebook.

## What each notebook contains

Each notebook has a "The problem" section, the four steps, "Reading the results", and "What to try next". It has no graded exercises and no solutions section.

- "Stop and think" items, each followed by its answer or discussion: benchmarking, dynamical_decoupling, layer_fidelity, noise_model, randomized_benchmarking, readout_mitigation, zero_noise_extrapolation, and nuclei.
- Worked examples with solutions: three in dynamical_decoupling, and one or more in each of randomized_benchmarking, layer_fidelity, readout_mitigation, and zero_noise_extrapolation.
- A Terms table at the end: every notebook. The [Glossary of terms](#glossary-of-terms) collects them, and the [Glossary of symbols](#glossary-of-symbols) lists the symbols.
- In nuclei only: a "Before you start" block at the top, with the prerequisites, a quick check with answers, and the objectives, and a "What you can now do" list at the end.
- "What to try next": a list of changes to make and questions to answer, with occasional hints and no solutions.

## Running the notebooks

Open each notebook from `04-Advanced-Concepts/notebooks`. By default every notebook runs on the Aer simulator with noise that the notebook chooses, so you can check each fit against known values. To measure a real qubit, set `USE_HARDWARE = True` in the Setup cell. [Simulator or hardware](#simulator-or-hardware) explains the switch.

## Running the scripts

Each notebook has a folder in `scripts/` with a `main.py` entry point. Run it from the `scripts` folder:

```bash
cd 04-Advanced-Concepts/scripts
uv run python benchmarking/main.py
uv run python benchmarking/main.py --hardware --qubit=0
uv run python benchmarking/main.py --help
```

The first command runs on the Aer simulator. The second runs on qubit 0 of `ibm_rensselaer` ([Simulator or hardware](#simulator-or-hardware)), and the third lists the options. The `uv run` prefix runs the script in the pinned environment of the project, as [Option A of the root README](../README.md#option-a-local-installation-with-uv) explains. If you use [Option C of the root README](../README.md#option-c-bring-your-own-environment), your own Python setup, write `python` without `uv run`. The notebooks show the commands in that form.

Every script except `noise_model` takes `--hardware`, `--backend`, and `--seed`. The main flags differ by script:

| Script | Main flags |
|---|---|
| `benchmarking` | `--qubit`, `--points`, `--precision`, `--t1-max`, `--t2star-max`, `--t2-max` |
| `noise_model` | `--t1`, `--t2`, `--step`, `--max-steps`, `--points` (simulator only) |
| `dynamical_decoupling` | `--qubit`, `--t-max`, `--pulse-error`, `--runtime-dd`, `--sweep-time` |
| `randomized_benchmarking` | `--qubit`, `--lengths`, `--sequences`, `--shots` |
| `layer_fidelity` | `--chain`, `--n-qubits`, `--lengths`, `--isolated` |
| `readout_mitigation` | `--qubit`, `--points`, `--shots`, `--randomizations` |
| `zero_noise_extrapolation` | `--qubits`, `--n-cx`, `--factors`, `--repeats` |
| `nuclei` | `--nucleus`, `--orbitals`, `--mappings`, `--ansatzes`, `--starts` |

`--chain` takes the physical qubits of the chain in order, for example `--chain 0 1 2 3`. `--runtime-dd` works only with `--hardware` and also runs IBM Runtime's own dynamical decoupling. `--sweep-time` sets the idle time of the pulse-count sweep in microseconds.

Two scripts have defaults that differ from the settings of their notebooks. The `nuclei` notebook computes helium-4, and the script computes the deuteron (`--nucleus 2H`). The `zero_noise_extrapolation` notebook measures the noise factors 1 to 5 with 500 repeats, and the script measures 1, 3, and 5 with 200 repeats.

The docstring of the `zero_noise_extrapolation` script says its hardware path is untested. The `nuclei` hardware run submits one set of jobs per pair of mapping and ansatz. Select a few pairs first.

## Simulator or hardware

Every notebook and every script runs on the Aer simulator by default. Each one except `noise_model` has exactly one switch for a run on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `USE_HARDWARE = True` in the Setup cell. The default is `USE_HARDWARE = False`. `HARDWARE_BACKEND` names the device.
- Script: add `--hardware`. The option `--backend NAME` chooses the device and has an effect only together with `--hardware`. Without `--hardware`, the script prints one line that says it ignores `--backend`, and runs on the simulator.

With the switch on, the run uses the device instead of the simulator. It connects with your default saved IBM account, so you need a saved IBM token. The script `02_save_token.py` in [`00-Setup-Start-Here`](../00-Setup-Start-Here/README.md) saves it. These notebooks and scripts have no option to choose another saved account, and they do not save job IDs for later retrieval, unlike the Unit 1 and Unit 2 scripts. Some modules differ on hardware:

- `nuclei`: the jobs of one optimization loop share one IBM Runtime session, which runs them one after another without sending each back to the queue.
- `nuclei`: on hardware it always uses shots, so `shots` becomes 4096 if it is 0.
- `layer_fidelity`: the script needs `--chain` together with `--hardware`, and the notebook needs `chain` when `USE_HARDWARE = True`.
- `zero_noise_extrapolation` and IBM's own mitigation in `readout_mitigation`: these hardware paths have not been run on the device.

`noise_model` has no switch. It reads the density matrix that the simulator computes, and a device cannot return one. To model a real qubit, give it the T1 and T2 that you measured with `benchmarking`.

Each `main.py` and each notebook except `noise_model` also has one constant, `SEED = 1`. With the same seed, a script run again, or a notebook run again from the top (Restart and Run All), prints the same numbers on the simulator. The script option `--seed` changes the seed. A run on hardware is never reproducible by seed, because the device adds its own noise.

The seed fixes every random choice on the simulator. These are the shot noise, the random gate sequences of `randomized_benchmarking` and `layer_fidelity`, and the coin tosses of `readout_mitigation`. They also include the noise realizations of `dynamical_decoupling`, and the starting angles and the transpiler choices of `nuclei`. The `dynamical_decoupling`, `readout_mitigation`, and `zero_noise_extrapolation` notebooks make one generator `rng` from `SEED` and pass it to every call. In these notebooks one cell run again in the same session draws new shot noise, and in `readout_mitigation` also new coin tosses. The `nuclei` notebook makes `rng` from `SEED` only for the Estimator of the nuclei scan, and passes `SEED` itself to the optimization runs. There a cell run again draws new shot noise only in the scan, and only when `shots` is above 0. The other runs start their own generator from `SEED` in each call, so a notebook and its script with the same settings draw the same numbers. `noise_model` needs no seed, because it computes the density matrices exactly, with no random choice.

`dynamical_decoupling` uses more than one generator. Its slow and fast noise offsets come from two more generators, made from `SEED` and `SEED + 1`, so that the circuits and the model curves see the same offsets. The Step 1 check of the average cosine of the phase error draws from a third generator made from `SEED`. Only the shot noise comes from `rng`, so a cell run again keeps the same offsets.

## Glossary of terms

Each notebook ends with its own table, "Terms". This glossary collects those tables in alphabetical order, and the First use column links the notebook that defines each term. Each term has one definition. When two notebooks use the same term, the second one uses the same definition, and the glossary links the notebook that comes first in [The notebooks](#the-notebooks). Three words have two meanings in this unit. Each meaning has its own entry, with its scope in the term:

- bias (single measurement) and bias (over repeated runs)
- decay rate $p$ and decay rate $b$
- residual (of a fit) and residual (of an estimate)

Some terms were first defined in earlier units. The Unit 4 notebooks define them again where they first use them, with a link to the earlier definition. From the setup folder, they are job and queue ([`00-Setup-Start-Here` Glossary of terms](../00-Setup-Start-Here/README.md#glossary-of-terms)). From Unit 1, they are:

- [Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb): simulator (the Aer simulator here), shot, transpile, readout, and readout error.
- [Notebook 01](../01-Building-Blocks/notebooks/01_One_Bit_Operators.ipynb): projector and outer product.
- [Notebook 03](../01-Building-Blocks/notebooks/03_Encodings.ipynb): penalty.
- [Notebook 04](../01-Building-Blocks/notebooks/04_Amplitudes_and_Phase.ipynb): global phase and barrier.
- [Notebook 09](../01-Building-Blocks/notebooks/09_Sampler_vs_Estimator.ipynb): Estimator, expectation value, standard error, error mitigation, and readout-error mitigation.
- [Notebook 11](../01-Building-Blocks/notebooks/11_Fermions.ipynb): orbital.

From Unit 3, they are second quantization and correlation energy ([hydrogen-molecule](../03-Applications/notebooks/hydrogen-molecule.ipynb)), binding energy ([deuteron](../03-Applications/notebooks/deuteron.ipynb)), and qubit mapping ([deuteron](../03-Applications/notebooks/deuteron.ipynb) and hydrogen-molecule). From Unit 2, it is ansatz ([vqa](../02-Assembling/notebooks/vqa.ipynb)).

| Term | Definition | First use |
|---|---|---|
| add in quadrature | to combine independent errors by squaring each, adding the squares, and taking the square root | [benchmarking](notebooks/benchmarking.ipynb) |
| Aer simulator | Qiskit's simulator: a program on an ordinary computer that computes what a quantum device would return, with noise that we choose. Also called Aer | [benchmarking](notebooks/benchmarking.ipynb) |
| aliasing | the effect that a fast oscillation sampled too sparsely looks like a slow one | [benchmarking](notebooks/benchmarking.ipynb) |
| amplification | the factor by which an extrapolation multiplies the random error of one measurement | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| amplitude damping | the loss of energy in which a qubit in $\lvert1\rangle$ falls to $\lvert0\rangle$, at the rate set by $T_1$ | [noise_model](notebooks/noise_model.ipynb) |
| attenuation | the factor $a = 1 - p_{01} - p_{10}$ by which the readout shrinks $\langle Z\rangle$ toward 0 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| average error $r$ | the probability that a gate gives a wrong answer for a typical input state, $r = (1-p)(d-1)/d$ | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| barrier | a Qiskit instruction that stops the transpiler from combining or canceling gates across it | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| basis gates | the short list of gates that a device runs directly. Also called native gates | [noise_model](notebooks/noise_model.ipynb) |
| bias (over repeated runs) | in zero_noise_extrapolation, the average of an estimate over many repeated runs, minus the ideal value | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| bias (single measurement) | in readout_mitigation, a measured value minus the true value | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| branch | one term $K_i\rho K_i^\dagger$ of the sum in a noise channel: one way the surroundings can act on the qubit | [noise_model](notebooks/noise_model.ipynb) |
| calibration page | the web page of a quantum computer that lists, for each qubit, measured values such as the decay times and the gate and readout errors | [benchmarking](notebooks/benchmarking.ipynb) |
| Carr-Purcell-Meiboom-Gill (CPMG) | the dynamical decoupling sequence of $n$ equal $X$ pulses, evenly spaced. For $n = 1$ it is the Hahn echo | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Clifford | a gate that sends each of the six states $\lvert 0\rangle, \lvert 1\rangle, \lvert \pm\rangle, \lvert {\pm i}\rangle$ (and their two-qubit products, for a pair) to another of them. One qubit has 24 Cliffords | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| closed set | a set of gates in which any gate applied after any other is again in the set | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| coherence | the off-diagonal entry $c$ of the density matrix: the relative-phase information that interference uses | [noise_model](notebooks/noise_model.ipynb) |
| coherent error | an error that pushes the state the same way every time, unlike a random error | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| confusion matrix $C$ | the $2\times2$ table of readout probabilities: the entry in row $i$ and column $j$ is the probability of reading $i$ when the qubit holds $j$. Each column adds up to 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| control electronics | the hardware that sends the control signals to the qubit | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| correlation | motion of the nucleons that depends on each other. Moves of one nucleon at a time cannot describe it. Moves of pairs can | [nuclei](notebooks/nuclei.ipynb) |
| cost | the sum of the squared residuals of a fit, the quantity that a least-squares fit minimizes | [benchmarking](notebooks/benchmarking.ipynb) |
| covariance matrix | a table of how the errors of the fitted parameters move together. Its diagonal holds their squared standard errors | [benchmarking](notebooks/benchmarking.ipynb) |
| crosstalk | a gate disturbing the qubits next to it | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| cycle | one repeat of the four pulses of XY4 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| decay rate $b$ | in zero-noise extrapolation, the constant $b$ in $\cos\theta\,e^{-b\lambda}$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| decay rate $p$ | in randomized benchmarking and layer fidelity, the fraction of the signal that survives one Clifford | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| decay time $\tau$ | the time in which the decaying part of a curve falls to $1/e \approx 37\%$ of its start | [benchmarking](notebooks/benchmarking.ipynb) |
| density matrix | the $2\times2$ matrix $\rho$ that holds the populations and the coherence of a qubit. Unlike a state vector, it can describe a mixed state | [noise_model](notebooks/noise_model.ipynb) |
| density-matrix simulator | an Aer mode that computes the full density matrix $\rho$ instead of sampling shots | [noise_model](notebooks/noise_model.ipynb) |
| depolarizing error | a noise in which, with some probability, the state of the qubits is replaced by a completely random state, and otherwise nothing happens | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| detuning $f$ | a frequency that we program on purpose into the Ramsey circuit, as the rotation `rz`$(2\pi f t)$ after the wait (50 kHz here) | [benchmarking](notebooks/benchmarking.ipynb) |
| dineutron | a nucleus of two neutrons. It does not exist in nature, but the model binds it as strongly as the deuteron | [nuclei](notebooks/nuclei.ipynb) |
| drift | a slow change of the properties and the noise of a device over minutes, so that circuits run at different times see different noise | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| dt | the sample time of the control electronics, one tick of their clock (about 0.22 ns on IBM devices) | [benchmarking](notebooks/benchmarking.ipynb) |
| dynamical decoupling (DD) | pulses inserted into the idle time of a qubit so that slow noise cancels: the echo idea applied to every idle qubit | [benchmarking](notebooks/benchmarking.ipynb) |
| ensemble of frequency offsets | many runs, each with its own fixed error in the qubit frequency, averaged together. In this unit the errors are fixed values spread over a Lorentzian distribution, which stand in for random draws | [noise_model](notebooks/noise_model.ipynb) |
| envelope | the smooth curve that the peaks of the fringes follow, $e^{-t/T_2^*}$ for the Ramsey signal | [benchmarking](notebooks/benchmarking.ipynb) |
| error mitigation | extra processing that corrects measured values for known hardware errors. Its methods estimate the ideal value from noisy runs, with no extra qubits | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| error per Clifford $r$ | the part of the output that one Clifford gets wrong, $(1-p)/2$ for one qubit | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| error per gate | the error per Clifford divided by the average number of gates in a Clifford (3.58 for one qubit) | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| error per layered gate (EPLG) | the average error $r$ of a typical link of a chain. Here it is measured per random two-qubit Clifford (about 1.5 CX gates) and not per gate | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Estimator | the Qiskit primitive that returns the expectation value $\langle O\rangle$ for a circuit and an operator $O$ | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| expectation value | the average result of a measurement over many shots, with each outcome counted as $+1$ or $-1$. For $Z$ it is $P(0) - P(1)$ | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| extrapolator | a fit model used to extend the data to $\lambda = 0$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| fast noise | noise that changes from one short stretch of time to the next within one run | [noise_model](notebooks/noise_model.ipynb) |
| fermion-to-qubit mapping | a qubit mapping for fermions: it writes each orbital as a qubit and repairs the signs of the fermion operators with strings of Pauli gates | [nuclei](notebooks/nuclei.ipynb) |
| floor | the survival probability of a fully random state, $1/d$: 0.5 for one qubit and 0.25 for a pair | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| frequency offset | the true qubit frequency minus the frequency that the control electronics assume, in rad/$\mu$s | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| fringes | the oscillation of the Ramsey signal at the detuning | [benchmarking](notebooks/benchmarking.ipynb) |
| gate fidelity | a number from 0 to 1 that says how close a gate is to perfect. A perfect gate has fidelity 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| gate folding | replacing a gate $G$ by $G\,G^\dagger\,G$, which does the same and adds noise | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| geometric mean | the $n$th root of a product of $n$ numbers | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| global phase | a factor of size 1 that multiplies every amplitude of a state. No measurement can see it | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| granularity | the block size in which the control hardware processes instructions. Every delay must be a multiple of it (16 dt on IBM devices) | [benchmarking](notebooks/benchmarking.ipynb) |
| Hahn echo | one flip ($X$) in the middle of a wait. It cancels every phase error that is constant during the wait | [benchmarking](notebooks/benchmarking.ipynb) |
| IBM Runtime | IBM's cloud service that runs jobs on IBM devices | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| ideal value | the value that a noiseless computer returns | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| idle | said of a qubit on which no gate acts, for example while it waits for another qubit or for a measurement | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| idle gate (`id`) | a gate that ideally does nothing but takes time, so that noise acts during it | [noise_model](notebooks/noise_model.ipynb) |
| interleaved RB | randomized benchmarking with one chosen gate placed between the random Cliffords, to measure the error of that gate | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| inverse | the gate $G^\dagger$ that undoes a gate $G$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| irreversible | said of an evolution that no gate can undo, because the information about which branch happened is lost | [noise_model](notebooks/noise_model.ipynb) |
| isospin | the label that tells a proton from a neutron | [nuclei](notebooks/nuclei.ipynb) |
| job | a batch of circuits sent to a device together, in one request | [benchmarking](notebooks/benchmarking.ipynb) |
| Kraus operator | one matrix $K_i$ of the short list that describes noise, through $\rho \to \sum_i K_i\rho K_i^\dagger$ | [noise_model](notebooks/noise_model.ipynb) |
| Lagrange form | a polynomial through given points, written as a weighted sum of the $y$ values | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| layer | a set of two-qubit gates, with no shared qubit, that run at the same time | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| layer fidelity (LF) | a score between 0 and 1 for a whole chain of qubits: the product of the process fidelities of its links | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| least squares | a fit that chooses the parameters that minimize the sum of the squared differences between model and data | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| link | a pair of neighboring qubits that a two-qubit gate can act on | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Lorentzian | a bell-shaped distribution with long tails, so that a few values lie far from the center | [benchmarking](notebooks/benchmarking.ipynb) |
| mean-field state | a state in which the nucleons move independently of each other | [nuclei](notebooks/nuclei.ipynb) |
| member | one draw of all the noise offsets of a run, in an ensemble of noise realizations | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| mitigated value | an estimate of the ideal value made by error mitigation | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| mixed state | a state that no single state vector describes, such as a qubit whose value a hidden coin toss decided | [noise_model](notebooks/noise_model.ipynb) |
| noise factor $\lambda$ | how much noise a circuit has relative to the original circuit: $\lambda = 1$ is the original, and $\lambda = 3$ has three times as much noise | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| noise model | a rule that tells a simulator what a device does to a state, here while the qubit waits | [noise_model](notebooks/noise_model.ipynb) |
| nuisance parameter | a fit parameter that the model needs but that is not of interest, such as the amplitude $A$ and the offset $B$ of a decay curve | [benchmarking](notebooks/benchmarking.ipynb) |
| optimization level | the setting that says how much the transpiler shortens a circuit. Level 0 does no shortening | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| optimizer | the stage of the transpiler that rewrites a circuit into a shorter one that does the same thing, by merging or removing gates | [benchmarking](notebooks/benchmarking.ipynb) |
| outer product | a column vector times a row vector, which gives a matrix. In $\lvert\psi\rangle\langle\psi\rvert$ the row holds the conjugated entries | [noise_model](notebooks/noise_model.ipynb) |
| P wave | a state of relative motion with one unit of angular momentum, in which the two particles rotate about each other | [nuclei](notebooks/nuclei.ipynb) |
| Pauli twirling | applying a randomly chosen Pauli gate before the measurement and undoing it in the answer, so that the readout error becomes the same for 0 and 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| phase | the angle $\varphi$ between the amplitudes of $\lvert0\rangle$ and $\lvert1\rangle$ in $(\lvert0\rangle + e^{i\varphi}\lvert1\rangle)/\sqrt2$ | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| phase error | the part of the phase that is wrong: $\varphi = \delta\,t$ after a time $t$ with a constant frequency offset $\delta$ | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| population | a diagonal entry of the density matrix: the probability of reading 0 or 1 | [noise_model](notebooks/noise_model.ipynb) |
| process fidelity (PF) | a score of a gate that compares its whole input-to-output map with the ideal one: 1 for the ideal gate and $1/d^2$ for the fully depolarizing map. With the decay rate $p$ it is $\mathrm{PF} = p + (1-p)/d^2$ | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| projector | an operator $P$ that gives the same result applied twice as once, $P^2 = P$. The expectation value of $\lvert 0\rangle\langle 0\rvert$ is the probability of reading 0 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| pulse | a short burst of control signal that applies an $X$ or a $Y$ gate | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| pure dephasing | the loss of phase without loss of energy, for example from a qubit frequency that jitters | [noise_model](notebooks/noise_model.ipynb) |
| pure dephasing time $T_\varphi$ | the time scale of the phase loss that does not come from energy loss, from $1/T_2 = 1/(2T_1) + 1/T_\varphi$ | [benchmarking](notebooks/benchmarking.ipynb) |
| pure state | a state that one state vector describes | [noise_model](notebooks/noise_model.ipynb) |
| qubit frequency | the energy difference between $\lvert1\rangle$ and $\lvert0\rangle$, written as a frequency. It sets how fast the phase of a superposition grows | [benchmarking](notebooks/benchmarking.ipynb) |
| queue | the waiting line of jobs for one device. A job waits in it behind the jobs of other users | [benchmarking](notebooks/benchmarking.ipynb) |
| Ramsey experiment | prepare $\lvert+\rangle$, wait a time $t$, and measure $\langle X\rangle$, for many $t$ | [benchmarking](notebooks/benchmarking.ipynb) |
| randomization | one circuit of a twirled run, with its own coin toss: flip the bit before the measurement, or do not | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| randomized benchmarking (RB) | measuring the error of gates from the decay of random gate sequences that ideally undo themselves | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| readout | the measurement that turns a qubit into a classical bit | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| readout error | a wrong measurement result: a qubit that holds 0 is read as 1, or one that holds 1 is read as 0 | [benchmarking](notebooks/benchmarking.ipynb) |
| reference state | the simplest filling for a nucleus: nucleons in the lowest free orbitals, spin up and down alternately | [nuclei](notebooks/nuclei.ipynb) |
| refocused | said of a phase spread that the second half of an echo undoes | [benchmarking](notebooks/benchmarking.ipynb) |
| residual (of a fit) | the data minus the fitted curve, at one point | [benchmarking](notebooks/benchmarking.ipynb) |
| residual (of an estimate) | an estimate minus the ideal value | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| resilience | IBM Runtime's name for error mitigation and for the options that control it | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Richardson extrapolation | the extrapolation with the one polynomial that passes through all the measured points (a parabola for three points) | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| rmse | the root-mean-square error: the square root of the average squared distance of one run from the ideal value, with $\text{rmse}^2 = \text{bias}^2 + \text{std}^2$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| schematic model | a simplified Hamiltonian that shows how a problem becomes a circuit, not what a real calculation gives | [nuclei](notebooks/nuclei.ipynb) |
| sector | the states of the register with the right numbers of nucleons of each kind, for one nucleus | [nuclei](notebooks/nuclei.ipynb) |
| sequence | $m$ random Cliffords followed by the one Clifford that undoes them all | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| shift | the term $b = p_{10} - p_{01}$ that the readout adds to $\langle Z\rangle$ | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| shot | one run of a circuit, which gives one answer (one bit for each measured qubit, or one $\pm1$ value of an observable) | [benchmarking](notebooks/benchmarking.ipynb) |
| shot noise | the random scatter of a result that comes from a finite number of shots | [noise_model](notebooks/noise_model.ipynb) |
| signal | the part of the survival probability that has not been scrambled, the survival probability minus the floor | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| slow noise | noise that stays the same during one run and changes from run to run | [noise_model](notebooks/noise_model.ipynb) |
| spread | the standard deviation of a set of results: of the survival probabilities of the sequences of one length, or of an estimate over many repeated runs | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| standard error | the typical size of the random scatter of an estimate around its true value. For an average of $N$ shots it is at most $1/\sqrt N$. Also called error bar | [benchmarking](notebooks/benchmarking.ipynb) |
| surroundings | everything the qubit is coupled to that we do not control, such as stray fields, vibrations of the chip, and neighboring qubits | [noise_model](notebooks/noise_model.ipynb) |
| survival probability | the fraction of shots that return the start state at the end of a sequence that ideally returns it ($\lvert0\rangle$ for one qubit, 00 for a pair) | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| T1 | the relaxation time: the time scale on which a qubit in $\lvert1\rangle$ falls to $\lvert0\rangle$ by itself, so that the stored bit flips | [benchmarking](notebooks/benchmarking.ipynb) |
| T2 | the dephasing time after an echo: the decay time of the phase signal when a Hahn echo cancels the part of the frequency error that is constant during one run | [benchmarking](notebooks/benchmarking.ipynb) |
| T2\* | the dephasing time seen by a Ramsey experiment: the decay time of the phase signal with every cause of phase loss acting, including a qubit frequency that differs from run to run | [benchmarking](notebooks/benchmarking.ipynb) |
| transpile | to rewrite a circuit in the gates that a device supports, with each qubit placed on a physical qubit. Also called compile | [benchmarking](notebooks/benchmarking.ipynb) |
| twirled readout error extinction (TREX) | IBM's readout mitigation: measurement twirling, then division by the factor learned from a twirled state with a known answer | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| unmitigated value | the value that the device returns when nothing is done about the noise | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| variance | the square of the standard deviation | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| virtual rotation | a rotation about $Z$ that the device makes by changing a software phase instead of sending a pulse, so that it costs no time and adds no error | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Wigner SU(4) limit | a nuclear force that acts the same between all four kinds of nucleon: proton or neutron, spin up or down | [nuclei](notebooks/nuclei.ipynb) |
| XY4 | the dynamical decoupling sequence that repeats the four pulses $X, Y, X, Y$ for as long as the wait lasts | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| zero-noise extrapolation (ZNE) | measuring a value at several noise factors $\lambda \ge 1$, fitting a curve, and reading the curve at $\lambda = 0$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |

## Glossary of symbols

This table lists the symbols that this unit adds to the [Unit 1 Glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols) and the [Unit 3 Glossary of symbols](../03-Applications/README.md#glossary-of-symbols). Symbols that keep their meaning from those tables, such as $\langle O\rangle$ (an expectation value), $R_y(\theta)$ (a rotation gate), $V_0$, and $\hbar\omega$, are not repeated. Times are in microseconds ($\mu$s) and energies in MeV. The rows are in the order Latin letters, Greek letters, and then accents and brackets. A Units entry of 1 means a pure number with no units, and n/a means an operator, a matrix, or a label.

Watch for these letters, which change meaning between notebooks:

- $A$, $B$: the amplitude and the offset of a fitted decay curve in four notebooks, and in `nuclei` $A$ is the number of nucleons.
- $a$: the phase of the gate `rz(a)` in `benchmarking` and `dynamical_decoupling`, an amplitude in `randomized_benchmarking` and `zero_noise_extrapolation`, the attenuation of the readout in `readout_mitigation`, and an empty orbital in `nuclei`.
- $b$: the shift of the readout in `readout_mitigation`, and the decay rate and the slope of a fitted line in `zero_noise_extrapolation`.
- $c$: the coherence in `noise_model` and the length of a block of fast noise in `dynamical_decoupling`.
- $e$: the error of a gate in `randomized_benchmarking` and `layer_fidelity`, and the average readout error in `readout_mitigation`. In $e^{-t/\tau}$ it is Euler's number.
- $k$: an index in most notebooks, the power of the stretched decay in `dynamical_decoupling`, and the kind of nucleon in `nuclei`.
- $N$, $n$: a number of shots, qubits, or CX gates, and in `nuclei` the neutron number. Each row below names the notebook.
- $P$: the projector $\lvert0\rangle\langle0\rvert$ in `randomized_benchmarking` and a Pauli string in `nuclei`. With a subscript, $P_j$ is a Kraus operator in `noise_model`, and $P(0)$, $P(1)$ are probabilities.
- $p$: the error of a pulse in `dynamical_decoupling`, the decay rate per Clifford in `randomized_benchmarking` and `layer_fidelity`, and the error of a CX gate in `zero_noise_extrapolation`.
- $t$: a time in most notebooks, and the kinetic matrix in `nuclei`.
- $Z$: the Pauli operator everywhere, and in `nuclei` also the proton number.
- $\beta$: an amplitude of a pure state in `noise_model`. With a subscript, $\beta_k$ is a coefficient of a fitted polynomial in `zero_noise_extrapolation`.
- $\gamma$: the half-width of the Lorentzian distribution of the slow frequency offsets in `benchmarking` and `dynamical_decoupling`, and the damping probability in `noise_model`. In Unit 1 it is a global phase, and in Units 2 and 3 the QAOA cost angle.
- $\lambda$: the noise factor in `zero_noise_extrapolation` and the dephasing probability in `noise_model`. In Units 1 to 3 it is the penalty weight.
- $\sigma$: the spread of the fast-noise offsets in `dynamical_decoupling`, and a standard error in `benchmarking`, `readout_mitigation`, and `zero_noise_extrapolation`.

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $A$, $B$ (decay fits) | the amplitude and the offset of a fitted decay curve, as in $A\,e^{-t/\tau} + B$ and $A\,p^m + B$. They absorb the preparation and readout errors. In `layer_fidelity`, $B$ is the floor $1/d$ | 1 | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb), [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $A$ (nuclei) | the number of nucleons of the nucleus, $A = Z + N$ | 1 | [nuclei](notebooks/nuclei.ipynb) |
| $A_i$, $P_j$ | the Kraus operators of amplitude damping ($A_0$, $A_1$) and of phase damping ($P_0$, $P_1$). The noise model uses the four products $P_jA_i$ | n/a | [noise_model](notebooks/noise_model.ipynb) |
| $a$ (benchmarking, dynamical decoupling) | the phase that the gate `rz(a)` adds to $\lvert1\rangle$, and the angle of $R_z(a)$ | rad | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $a$, $b$ (randomized benchmarking) | the amplitudes of a qubit state $a\lvert0\rangle + b\lvert1\rangle$, in the check of the projector $P$ | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $a$, $b$ (readout) | the attenuation and the shift of the readout in $\langle Z\rangle_m = a z + b$, with $a = 1 - p_{01} - p_{10}$ and $b = p_{10} - p_{01}$ | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $a$ (zero-noise extrapolation) | the amplitude of the exponential model $a\,e^{-b\lambda}$, which is its value at $\lambda = 0$ | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $a_k$ | the attenuation of qubit $k$ under the twirl | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $b$ (zero-noise extrapolation) | the decay rate in $\langle ZZ\rangle = \cos\theta\,e^{-b\lambda}$, with $b = -N\ln(1-p)$. In the least-squares weights, $b$ is the slope of the fitted line | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $C$ | the confusion matrix: the entry in row $i$ and column $j$ is the probability to read $i$ when the qubit holds $j$ | n/a | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $c$, $\bar c$ (noise model) | the coherence, the off-diagonal entry of $\rho$, and its complex conjugate | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $c$ (dynamical decoupling) | the length of one block of fast noise, `CORRELATION` $= 20\,\mu$s | $\mu$s | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $c_i$, $x_i$, $y_i$ | the weight of point $i$ in a mitigated value $\sum_i c_i y_i$, and the noise factor and the measured value of point $i$ | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $c_{k,p}$, $c^\dagger_{k,p}$ | the fermion operators of Unit 1 with one extra label: they remove and add a nucleon of kind $k$ in the oscillator state $\lvert p\rangle$ | n/a | [nuclei](notebooks/nuclei.ipynb) |
| $c_P$ (nuclei) | the coefficient of the Pauli string $P$ in $\mathcal H$, in the shot-noise formula | MeV | [nuclei](notebooks/nuclei.ipynb) |
| $d$ | the number of outcomes of the measured qubits: 2 for one qubit, 4 for a pair | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $e$ (gate error) | the depolarizing error of a gate: the probability that it replaces the state by a random one. In `layer_fidelity`, $e_i$ is also the process error of link $i$ | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $e$ (readout) | the average readout error of the two bits, $(p_{01} + p_{10})/2$ | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $F(m)$ | the survival probability after $m$ Cliffords: the fraction of shots that return the start state | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $f$ (benchmarking) | the detuning, the frequency programmed into the Ramsey circuit, 50 kHz | kHz | [benchmarking](notebooks/benchmarking.ipynb) |
| $f$ (readout) | the fraction of the shots that have the $X$ flip | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $G$, $G^\dagger$, $U$, $U^\dagger$ | a gate and its inverse, and a whole circuit and its inverse, in gate folding | n/a | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $i$, $j$, $a$, $b$ (nuclei) | orbital numbers in the lists of moves: a pair move $(i, j, a, b)$ takes two nucleons from the occupied orbitals $i$ and $j$ to the empty orbitals $a$ and $b$, and a single move $(i, a)$ takes one nucleon from $i$ to $a$ | n/a | [nuclei](notebooks/nuclei.ipynb) |
| $K_i$, $K_i^\dagger$ | a Kraus operator and its conjugate transpose | n/a | [noise_model](notebooks/noise_model.ipynb) |
| $k$ (dynamical decoupling) | the number of a piece of the idle time, and the power of the stretched decay $A\,e^{-(t/\tau)^k} + B$ | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $k$ (gate counts) | the number of gates in a Clifford (`randomized_benchmarking`) or of CX gates in a two-qubit Clifford (`layer_fidelity`) | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $k$ (nuclei) | the kind of a nucleon: proton or neutron, spin up or down | n/a | [nuclei](notebooks/nuclei.ipynb) |
| $L_i(x)$ | the polynomial $\prod_{j\ne i} (x - x_j)/(x_i - x_j)$, which is 1 at the noise factor $x_i$ and 0 at the other noise factors. Its value at 0 is the weight $c_i$ | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $m$ | the number of random Cliffords in a sequence, the sequence length | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $N$ (shots) | the number of shots in an average (`benchmarking`, `readout_mitigation`). `zero_noise_extrapolation` and `nuclei` write $N_\text{shots}$ | 1 | [benchmarking](notebooks/benchmarking.ipynb) |
| $N$ (layer fidelity) | the number of qubits of the chain, which has $N-1$ links | 1 | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $N$, $n$ (zero-noise extrapolation) | the number of CX gates of the circuit before folding. The code argument of `build_circuit(n)` is $n$ | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $N$, $Z$ (nuclei) | the neutron number and the proton number of the nucleus | 1 | [nuclei](notebooks/nuclei.ipynb) |
| $N_k$, $N_k^\text{target}$ | the number of nucleons of kind $k$, and the number that the nucleus should have, in the penalty | 1 | [nuclei](notebooks/nuclei.ipynb) |
| $n$ (dynamical decoupling) | the number of pulses of a sequence, which sit at the centers of $n$ equal slices of the wait | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $n$ (readout) | the number of qubits read together | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $n_{k,p}$ | the occupation operator $c^\dagger_{k,p}c_{k,p}$ | n/a | [nuclei](notebooks/nuclei.ipynb) |
| $n_\text{orb}$ | the number of oscillator states for each kind of nucleon. The register has $4\,n_\text{orb}$ qubits | 1 | [nuclei](notebooks/nuclei.ipynb) |
| $P$ (randomized benchmarking) | the projector $\lvert0\rangle\langle0\rvert$, whose expectation value is the probability of reading 0 | n/a | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $P$ (nuclei) | a Pauli string of $\mathcal H$, with coefficient $c_P$ | n/a | [nuclei](notebooks/nuclei.ipynb) |
| $P(0)$, $P(1)$, $P_m$ | the probabilities to read 0 and 1, and the same probabilities as the readout reports them (subscript $m$ for measured). In `benchmarking`, $P(t)$ is the probability that a qubit is still in $\lvert1\rangle$ after a time $t$ | 1 | [benchmarking](notebooks/benchmarking.ipynb), [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $p$ (dynamical decoupling) | the error of a pulse: the probability that it replaces the qubit by a random state (`pulse_error`) | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $p$ (randomized benchmarking, layer fidelity) | the decay rate per Clifford: the fraction of the signal that survives one Clifford | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $p$ (zero-noise extrapolation) | the depolarizing error of each CX gate, 1% | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $p_0$, $p_1$ | the populations, the diagonal entries of $\rho$: the probabilities of reading 0 and 1 | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $p_{01}$, $p_{10}$ | the probability to read 1 when the qubit holds 0, and to read 0 when it holds 1 | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $q$ | the probability that each qubit is read wrongly, in a suggestion of What to try next | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $R$ | the number of randomizations of a twirled run | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $r$ | the error per Clifford, $(1-p)/2$ for one qubit (`randomized_benchmarking`), and the average error $(1-p)(d-1)/d$ (`layer_fidelity`) | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $r_\text{gate}$ | the error per gate, about $r/3.58$ for one qubit | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $S_{xx}$ | the sum $\sum_i (x_i - \bar x)^2$ in the least-squares weights | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $s_k$ | the sign of piece $k$ of the idle time: $+1$ before the first pulse, $-1$ after it, and so on | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $T$ (benchmarking) | the decay time of a Gaussian-shaped decay $e^{-(t/T)^2}$ | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $T_1$, $T_2$, $T_2^*$ | the decay times of the bit (T1), of the phase with an echo (T2), and of the phase in a Ramsey experiment (T2\*). In `dynamical_decoupling`, $T_2 = 70\,\mu$s is the input of the relaxation model, and the echo there gives a shorter time because that notebook adds fast noise | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $T_\varphi$ | the pure dephasing time, $1/T_\varphi = 1/T_2 - 1/(2T_1)$ | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $t$ (time) | a time: a delay, an idle time, or the duration of one step of the noise model | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $t$, $t_{pq}$ (nuclei) | the kinetic matrix of the deuteron notebook, and its entries | MeV | [nuclei](notebooks/nuclei.ipynb) |
| $v$ | a true expectation value, which the simulated readout reports as $0.94\,v + 0.02$ | 1 | [benchmarking](notebooks/benchmarking.ipynb) |
| $z$ | the true $\langle Z\rangle$, before the readout error | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $\alpha$, $\beta$ | the two amplitudes of a pure state $(\alpha, \beta)^T$ | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $\beta_0$, $\beta_1$, $\beta_2$ | the coefficients of the polynomial models $\beta_0 + \beta_1\lambda$ and $\beta_0 + \beta_1\lambda + \beta_2\lambda^2$. The value at $\lambda = 0$ is $\beta_0$ | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $\gamma$ (benchmarking, dynamical decoupling) | the half-width of the Lorentzian distribution of the slow frequency offsets: the offset at which the distribution falls to half its peak height, $\gamma = 0.01$ rad/$\mu$s. The slow noise alone makes the signal decay as $e^{-\gamma t}$ | rad/$\mu$s | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $\gamma$ (noise model) | the damping probability: the probability that a qubit in $\lvert1\rangle$ falls to $\lvert0\rangle$ during one step of duration $t$, $\gamma = 1 - e^{-t/T_1}$ | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $\Delta t_k$ | the length of piece $k$ of the idle time | $\mu$s | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $\delta$, $\delta_k$ | the frequency offset of the qubit, and its value in piece $k$ of the idle time | rad/$\mu$s | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $\varepsilon$ | the fraction of the signal that one gate loses | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $\varepsilon_1$ | the lowest eigenvalue of $t_{pq}$: the energy of one nucleon in the lowest oscillator state | MeV | [nuclei](notebooks/nuclei.ipynb) |
| $\theta$ (readout, zero-noise extrapolation) | the angle of the $R_y$ gate that prepares the test state, so that the true $\langle Z\rangle$ is $\cos\theta$ | rad | [readout_mitigation](notebooks/readout_mitigation.ipynb), [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $\lambda$ (noise model) | the dephasing probability: the probability that the surroundings scramble the phase of the $\lvert1\rangle$ component during one step, $\lambda = 1 - e^{-2t/T_\varphi}$ | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $\lambda$ (zero-noise extrapolation) | the noise factor: how much noise a circuit has relative to the original circuit. $\lambda = 1$ is the circuit as it is, and $\lambda = 3$ has three times as much noise | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $\rho$ | the density matrix of a qubit | n/a | [noise_model](notebooks/noise_model.ipynb) |
| $\sigma$ (dynamical decoupling) | the standard deviation of the fast-noise offsets, `FAST_SIGMA` $= 0.055$ rad/$\mu$s | rad/$\mu$s | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $\sigma$, $\sigma(R)$, $\sigma_{T_2}$ | a standard error: of one measured value (`zero_noise_extrapolation`), of the twirled result with $R$ randomizations (`readout_mitigation`), and of the fitted $T_2$ (`benchmarking`) | 1, or $\mu$s for $\sigma_{T_2}$ | [benchmarking](notebooks/benchmarking.ipynb), [readout_mitigation](notebooks/readout_mitigation.ipynb), [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $\tau$ | the decay time of a fitted curve: the time in which the decaying part falls to $1/e$ of its start | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $\varphi$ | a phase: the phase error of an idle qubit, and the phase of the Ramsey fringes in the fit | rad | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $\langle Z\rangle_m$ | the expectation value that the readout reports, with the readout error | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $\bar x$, $\bar y$ | the means of the noise factors and of the measured values | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
