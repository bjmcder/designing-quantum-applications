# Unit 4: Advanced concepts (optional)

By the end of this unit you will be able to measure how long a qubit keeps its state, fit the decay curve, and predict a circuit result from the fitted times. You will also be able to compare ways to reduce the error in a measured result, and to run a variational energy calculation for a small nucleus. The notebooks run on the simulator on your own computer, and each can also run on `ibm_rensselaer`. Units 1 to 3 do not depend on this unit, so you can skip it.

## Before you start

The notebooks assume Unit 1 (in particular the Estimator, expectation values, and Pauli operators) and Python with NumPy. Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols). The `nuclei` notebook also assumes the `deuteron` and `hydrogen-molecule` notebooks in `03-Applications/notebooks`. Each notebook starts with a prerequisites line that links to the earlier notebooks it builds on. The notebooks fit curves with SciPy and explain each fit where it appears.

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
| 7 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) | estimate a noise-free value from runs with added noise, and say when this fails | benchmarking, randomized_benchmarking, readout_mitigation |
| 8 | [nuclei](notebooks/nuclei.ipynb) | find the energy of a small nucleus with a variational solver, and compare qubit mappings and trial circuits | Unit 1 (Notebook 11), `deuteron` and `hydrogen-molecule` in Unit 3 |

Notebooks 2 to 4 need only benchmarking, so take them in any order after it. Notebook 5 also uses noise_model for one optional step, and notebook 7 needs notebook 6 (read the derivation of $\langle Z\rangle=\cos\theta$ there). Notebooks 6 and 8 cite no other Unit 4 notebook.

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
uv run python benchmarking/main.py --hardware --qubit=0
uv run python benchmarking/main.py --help
```

Without `--hardware`, the script uses the Aer simulator. If you use Option C of the root README, write `python` without `uv run`. The main flags differ by script:

| Script | Main flags |
|---|---|
| `benchmarking` | `--qubit`, `--points`, `--precision`, `--t1-max`, `--t2star-max`, `--t2-max` |
| `noise_model` | `--t1`, `--t2`, `--step`, `--max-steps`, `--points` (simulator only) |
| `dynamical_decoupling` | `--qubit`, `--t-max`, `--pulse-error`, `--runtime-dd`, `--sweep-time` |
| `randomized_benchmarking` | `--qubit`, `--lengths`, `--sequences`, `--shots`, `--seed` |
| `layer_fidelity` | `--chain`, `--n-qubits`, `--lengths`, `--isolated` |
| `readout_mitigation` | `--qubit`, `--points`, `--shots`, `--randomizations` |
| `zero_noise_extrapolation` | `--qubits`, `--n-cx`, `--factors`, `--repeats` |
| `nuclei` | `--nucleus`, `--orbitals`, `--mappings`, `--ansatzes`, `--starts` |

The docstring of the `zero_noise_extrapolation` script says its hardware path is untested. The `nuclei` hardware run submits one set of jobs per pair of mapping and ansatz. Select a few pairs first.

## Simulator or hardware

Every notebook and every script runs on the Aer simulator by default. Each one except `noise_model` has exactly one switch for a run on the campus quantum computer `ibm_rensselaer`:

- Notebook: set `USE_HARDWARE = True` in the Setup cell. The default is `USE_HARDWARE = False`. `HARDWARE_BACKEND` names the device.
- Script: add `--hardware`. The option `--backend NAME` chooses the device and has an effect only together with `--hardware`. Without `--hardware`, the script prints one line that says it ignores `--backend`, and runs on the simulator.

With the switch on, the run uses the device instead of the simulator. It connects with your default saved IBM account, so you need a saved IBM token. The script `02_save_token.py` in [`00-Setup-Start-Here`](../00-Setup-Start-Here/README.md) saves it. These notebooks and scripts have no option to choose another saved account, and they do not save job IDs for later retrieval, unlike the Unit 1 and Unit 2 scripts. The jobs of one `nuclei` optimization loop share one session, and on hardware `nuclei` always samples: `shots` becomes 4096 if it is 0. The `layer_fidelity` script needs `--chain` together with `--hardware`. The hardware paths of `zero_noise_extrapolation` and of IBM's own mitigation in `readout_mitigation` have not been run on the device.

`noise_model` has no switch. It reads the density matrix that the simulator computes, and a device cannot return one. To model a real qubit, give it the T1 and T2 that you measured with `benchmarking`.

Each `main.py` and each notebook except `noise_model` also has one constant, `SEED = 1`. With the same seed, a second run on the simulator prints the same numbers. The script option `--seed` changes the seed. A run on hardware is never reproducible by seed, because the device adds its own noise.

The seed fixes every random choice on the simulator. These are the shot noise, the random gate sequences of `randomized_benchmarking` and `layer_fidelity`, and the coin tosses of `readout_mitigation`. They also include the noise realizations of `dynamical_decoupling`, and the starting angles and the transpiler choices of `nuclei`. The `dynamical_decoupling`, `readout_mitigation`, and `zero_noise_extrapolation` runs draw from one generator made from `SEED`, and their notebooks pass that generator to every call, so a repeated run in the notebook gets new noise. The other runs start their own generator from `SEED`, so a notebook and its script with the same settings draw the same numbers. `noise_model` needs no seed, because it computes the density matrices exactly, with no random choice.

## Glossary of terms

Each notebook ends with its own table, "Terms". This glossary collects those tables in alphabetical order, and the First use column links the notebook that defines each term. When two notebooks define the same term, the glossary keeps the definition of the notebook that comes first in [The notebooks](#the-notebooks). Some terms were first defined in Units 1 to 3, and the Unit 4 notebooks restate them with a link to that definition. From Unit 1, they are readout ([Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb)), orbital ([Notebook 11](../01-Building-Blocks/notebooks/11_Fermions.ipynb)), and penalty ([Notebook 03](../01-Building-Blocks/notebooks/03_Encodings.ipynb)). From Unit 3, they are second quantization and correlation energy ([hydrogen-molecule](../03-Applications/notebooks/hydrogen-molecule.ipynb)), and qubit mapping and ansatz ([deuteron](../03-Applications/notebooks/deuteron.ipynb) and hydrogen-molecule).

| Term | Definition | First use |
|---|---|---|
| add in quadrature | Square, add, take the root (for independent errors) | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| Aer | Qiskit's simulator, which runs on your computer and can add noise | [noise_model](notebooks/noise_model.ipynb) |
| Aer, Estimator, IBM Runtime | the simulator, the tool that returns $\langle O\rangle$, and IBM's cloud service | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Aer simulator | Program that mimics a noisy quantum device | [benchmarking](notebooks/benchmarking.ipynb) |
| Aer, standard error, shots | Qiskit's simulator; typical size of the random error of a value; repetitions of a circuit | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Aliasing | A fast oscillation sampled too sparsely looks slow | [benchmarking](notebooks/benchmarking.ipynb) |
| amplitude damping | The fall from 1 to 0 (T1) | [noise_model](notebooks/noise_model.ipynb) |
| attenuation $a$, shift $b$ | $\langle Z\rangle_m = a z + b$, with $a = 1 - p_{01} - p_{10}$, $b = p_{10} - p_{01}$ | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| average error $r$ | Chance of a wrong answer for a typical input: $r=(1-p)(d-1)/d$ | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Barrier | A marker that stops the compiler from combining gates across it | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| basis gates | The gates a device or simulator implements natively | [noise_model](notebooks/noise_model.ipynb) |
| bias | Measured value minus true value | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| branch | One term K rho K-dagger of the sum: one way the surroundings can act | [noise_model](notebooks/noise_model.ipynb) |
| Calibration page | Web page listing measured times and errors for each qubit of a device | [benchmarking](notebooks/benchmarking.ipynb) |
| Clifford | One of 24 single-qubit gates that send each of the six states $\lvert 0\rangle, \lvert 1\rangle, \lvert +\rangle, \lvert -\rangle, \lvert {+i}\rangle, \lvert {-i}\rangle$ to another of them | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Closed set | A set of gates where any gate applied after any other is again in the set | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| coherence | The off-diagonal entry c: the relative-phase information used by interference | [noise_model](notebooks/noise_model.ipynb) |
| compile, optimization level | Rewrite a circuit for a device; how much the compiler shortens it | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| compile, optimizer | translate a circuit to device gates; the step that shortens circuits | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| compile, optimizer, barrier | Convert a circuit to device gates; the step that shortens circuits; a line that stops merging across it | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| Compile (transpile) | Rewrite a circuit in the gates a device supports | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| confusion matrix $C$ | The 2 x 2 table of readout probabilities, columns adding to 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| control electronics | the hardware that sends signals to the qubit | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| correlation | Motion of the nucleons that depends on each other. Moves of one nucleon at a time cannot describe it, moves of pairs can | [nuclei](notebooks/nuclei.ipynb) |
| Covariance matrix | Table of how parameter errors move together; diagonal is the squared standard errors | [benchmarking](notebooks/benchmarking.ipynb) |
| CPMG | $n$ evenly spaced $X$ pulses | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| crosstalk | A gate disturbing the qubits next to it | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| decay rate $b$ | The rate in $e^{-b\lambda}$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Decay rate $p$ | The fraction of the signal that survives one Clifford | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Decay time, $\tau$ | Time for the decaying part to fall to $1/e$ | [benchmarking](notebooks/benchmarking.ipynb) |
| density matrix | A 2x2 matrix holding populations and coherence; can describe mixed states | [noise_model](notebooks/noise_model.ipynb) |
| density-matrix simulator | An Aer mode that tracks the full rho instead of sampling shots | [noise_model](notebooks/noise_model.ipynb) |
| depolarizing error | with probability $p$ the qubit becomes a completely random state | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Detuning, $f$ | Frequency offset we program on purpose in the Ramsey circuit | [benchmarking](notebooks/benchmarking.ipynb) |
| dineutron | A nucleus of two neutrons. It does not exist in nature, but the model binds it as strongly as the deuteron | [nuclei](notebooks/nuclei.ipynb) |
| drift, idle | Slow change of device noise with time; a qubit waiting while other gates run | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| dt, granularity | Tick of the control clock, and the block size delays must be a multiple of | [benchmarking](notebooks/benchmarking.ipynb) |
| Dynamical decoupling | Flips inserted in idle time so slow noise cancels | [benchmarking](notebooks/benchmarking.ipynb) |
| dynamical decoupling (DD) | pulses inserted into idle time to cancel phase error | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $e$ | Average error rate of the two bits, $(p_{01} + p_{10})/2$ | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| ensemble of frequency offsets | Many runs, each with a fixed random frequency error, averaged | [noise_model](notebooks/noise_model.ipynb) |
| error bar (standard error) | Typical random scatter of a result from the finite number of shots | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| error mitigation, mitigated value | Methods that estimate the ideal value from noisy runs, and the estimate they give | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Error per Clifford $r$ | $(1-p)/2$, the part of the output that is wrong per Clifford | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Error per gate | The error per Clifford divided by the average number of gates in a Clifford, 3.58 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| error per layered gate (EPLG) | Average error $r$ of a typical link of the chain, per random two-qubit Clifford (about 1.5 CX gates) and not per gate | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| expectation value $\langle O\rangle$ | Average of the $\pm1$ answer of an observable over many runs | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| expectation value $\langle Z\rangle$ | Average of $+1$ (outcome 0) and $-1$ (outcome 1) over shots, $P(0) - P(1)$ | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| extrapolator, Richardson extrapolation | A fit model used to extend the data to $\lambda = 0$; the parabola through three points | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| fast noise, slow noise | Fast: changes from step to step. Slow: fixed during a circuit, varies between runs | [noise_model](notebooks/noise_model.ipynb) |
| fermion-to-qubit mapping | A qubit mapping for fermions: it writes each orbital as qubits and repairs the signs of the fermion operators with strings of Pauli gates | [nuclei](notebooks/nuclei.ipynb) |
| floor $B$ | Value of $F$ for a scrambled pair, $1/d = 1/4$ | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Floor of 0.5 | The survival of a fully random state, which reads 0 half the time | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| frequency offset | true qubit frequency minus the frequency the controls assume, in rad/$\mu$s | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Fringes, envelope | Oscillation of the Ramsey signal, and the smooth decay its peaks follow | [benchmarking](notebooks/benchmarking.ipynb) |
| Gate fidelity | A number from 0 to 1 that says how close a gate is to perfect; 1 is perfect | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| geometric mean | The $n$th root of a product of $n$ numbers | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| global phase | an overall phase that no measurement can see | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| granularity | delays must be a multiple of 16 dt | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Hahn echo | Wait, flip, wait again; cancels constant phase errors | [benchmarking](notebooks/benchmarking.ipynb) |
| IBM Runtime, resilience | IBM's service for running jobs; its name for mitigation options | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| ideal value | Value from a noiseless computer | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| idle | no gate acts on the qubit | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| idle gate (`id`) | A gate that ideally does nothing but takes time, so noise acts during it | [noise_model](notebooks/noise_model.ipynb) |
| idle qubits | Qubits that take no part in a gate of the layer | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Interleaved RB | RB with one chosen gate placed between the random Cliffords, to benchmark that gate | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| inverse, gate folding | The gate that undoes $G$; replacing $G$ by $G\,G^\dagger\,G$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| irreversible | Cannot be undone by any gate, because information was lost | [noise_model](notebooks/noise_model.ipynb) |
| isospin | The label that tells a proton from a neutron | [nuclei](notebooks/nuclei.ipynb) |
| job, queue | One request to a device; the line of jobs waiting to run | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Job, queue wait | A batch of circuits sent together, and the wait behind other users | [benchmarking](notebooks/benchmarking.ipynb) |
| Kraus operator | A small matrix; a short list of them describes noise | [noise_model](notebooks/noise_model.ipynb) |
| Lagrange form | A polynomial through points written as a weighted sum of the $y$ values | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| layer | A set of two-qubit gates, with no shared qubit, that run at the same time | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| layer fidelity (LF) | Score between 0 and 1 for a whole chain: the product of the process fidelities of its links | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| least squares | Choose the parameters that minimize the sum of squared differences between model and data | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| link | A pair of neighboring qubits that a two-qubit gate can act on | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Lorentzian | Bell-shaped distribution with long tails | [benchmarking](notebooks/benchmarking.ipynb) |
| mean-field state | A state in which the nucleons move independently of each other | [nuclei](notebooks/nuclei.ipynb) |
| member | one draw of all the noise offsets of a run | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| Native gates | The gates the hardware performs directly | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| noise factor $\lambda$ | How much noise a circuit has relative to the original | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| noise model | A rule that tells a simulator what the device does to a state while it waits | [noise_model](notebooks/noise_model.ipynb) |
| Nuisance parameter | Fit parameter needed by the model but not wanted ($A$, $B$) | [benchmarking](notebooks/benchmarking.ipynb) |
| Optimizer | A compiler stage that simplifies circuits by merging or deleting gates | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| outer product | A column vector times the conjugated row vector, giving a matrix | [noise_model](notebooks/noise_model.ipynb) |
| P wave | A state of relative motion with one unit of angular momentum | [nuclei](notebooks/nuclei.ipynb) |
| $p_{01}$, $p_{10}$ | Chance that a held 0 is read as 1, and that a held 1 is read as 0 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| `p01`, `p10` | Chance that a 0 is read as 1, and that a 1 is read as 0 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Pauli twirling | A random flip before the measurement, undone in the answer; makes the error symmetric | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| phase, phase error | angle between the two amplitudes; the part of it that is wrong | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| population | A diagonal entry of the density matrix: the probability of reading 0 or 1 | [noise_model](notebooks/noise_model.ipynb) |
| process fidelity (PF) | Score of one link that compares its whole input-to-output map with the ideal one: $\mathrm{PF} = p + (1-p)/d^2$ | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Projector | The matrix $\lvert 0\rangle\langle 0\rvert$ whose expectation value is the probability of reading 0 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| pulse | a short burst of control signal that applies an $X$ or $Y$ gate | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| pure / mixed state | Pure: one known state vector. Mixed: not knowing which state, no single vector | [noise_model](notebooks/noise_model.ipynb) |
| pure dephasing | Loss of phase without loss of energy, for example from a jittering qubit frequency | [noise_model](notebooks/noise_model.ipynb) |
| quadrature | For independent errors: square, add, take the square root | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Qubit frequency | Energy difference of $\lvert1\rangle$ and $\lvert0\rangle$ as a frequency; sets how fast the phase grows | [benchmarking](notebooks/benchmarking.ipynb) |
| Ramsey experiment | Prepare $\lvert+\rangle$, wait, measure $\langle X\rangle$ | [benchmarking](notebooks/benchmarking.ipynb) |
| randomization, $R$ | One circuit with one coin toss (flip or not); $R$ is the number of them | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| Randomized benchmarking (RB) | Measuring the error of gates from the decay of random gate sequences that ideally undo themselves | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| readout | The measurement that turns a qubit into a classical bit | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| Readout error | Chance that a measured 0 or 1 is wrong (here 2% and 4%) | [benchmarking](notebooks/benchmarking.ipynb) |
| reference state | The simplest filling for a nucleus: nucleons in the lowest free orbitals, spin up and down alternately | [nuclei](notebooks/nuclei.ipynb) |
| Refocused | Phase spread undone by the echo | [benchmarking](notebooks/benchmarking.ipynb) |
| Residual | Data minus fit | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Residual, cost | Data minus fit, and the sum of their squares | [benchmarking](notebooks/benchmarking.ipynb) |
| rmse | Square root of the average squared distance of one run from the ideal; $\text{rmse}^2 = \text{bias}^2 + \text{std}^2$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| `rz`$(a)$ | Gate that adds the phase $a$ to $\lvert1\rangle$ relative to $\lvert0\rangle$ | [benchmarking](notebooks/benchmarking.ipynb) |
| $S$ gate | Leaves $\lvert 0\rangle$ unchanged and multiplies the amplitude of $\lvert 1\rangle$ by $i$ | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| schematic model | A simplified Hamiltonian that shows how a problem becomes a circuit, not what a real calculation gives | [nuclei](notebooks/nuclei.ipynb) |
| sector | The states of the register with the right numbers of nucleons of each kind, for one nucleus | [nuclei](notebooks/nuclei.ipynb) |
| sequence | $m$ random Cliffords followed by the Clifford that undoes them all | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Shot | One run of a circuit, giving one $\pm1$ answer | [benchmarking](notebooks/benchmarking.ipynb) |
| shot noise | Random scatter from a finite number of shots | [noise_model](notebooks/noise_model.ipynb) |
| signal | The part of the answer that has not been scrambled | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Slow drift | Qubit properties changing over minutes | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| spread | Standard deviation of an estimate over repeated runs | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Spread (std) | Standard deviation of the survival of the sequences of one length | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Standard error | Typical random scatter of an estimate around its true value | [benchmarking](notebooks/benchmarking.ipynb) |
| surroundings | Everything the qubit is coupled to that we do not control | [noise_model](notebooks/noise_model.ipynb) |
| Survival probability | The chance of reading 0 at the end of a sequence that ideally returns $\lvert 0\rangle$ | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| survival probability $F(m)$ | Fraction of shots in which both qubits read 0 | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $T_\varphi$ | Pure dephasing time, from $1/T_2 = 1/(2T_1) + 1/T_\varphi$ | [benchmarking](notebooks/benchmarking.ipynb) |
| T1 | Time for a qubit in $\lvert1\rangle$ to fall to $\lvert0\rangle$ (decay time of the bit) | [benchmarking](notebooks/benchmarking.ipynb) |
| T2 | Decay time of the echo signal (fast noise and energy loss only) | [benchmarking](notebooks/benchmarking.ipynb) |
| T2* | Coherence time of a Ramsey experiment, shortened by slow noise | [noise_model](notebooks/noise_model.ipynb) |
| T2\* | Decay time of the Ramsey signal (all dephasing) | [benchmarking](notebooks/benchmarking.ipynb) |
| transpile | Rewrite a circuit in the gates a device supports | [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| Transpile, optimizer | Rewrite a circuit into supported gates, and simplify it | [benchmarking](notebooks/benchmarking.ipynb) |
| TREX | IBM's twirled readout error extinction: twirling plus dividing by the learned factor | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| unmitigated value | Value from the device with no correction | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| variance, amplification | Square of the standard deviation; factor by which extrapolation multiplies the random error | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| Virtual rotation about $Z$ | A software phase change that costs no time and adds no error | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| Wigner SU(4) limit | A nuclear force that acts the same between all four kinds of nucleon: proton or neutron, spin up or down | [nuclei](notebooks/nuclei.ipynb) |
| XY4, cycle | the pulses $X, Y, X, Y$; one repeat of the four is a cycle | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| zero-noise extrapolation | Fit the values at $\lambda > 0$ and read the fit at $\lambda = 0$ | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |

## Glossary of symbols

This table lists the symbols that this unit adds to the [Unit 1 Glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols) and the [Unit 3 Glossary of symbols](../03-Applications/README.md#glossary-of-symbols). Symbols that keep their meaning from those tables, such as $\langle O\rangle$ (an expectation value), $R_y(\theta)$ (a rotation gate), $V_0$, and $\hbar\omega$, are not repeated. Times are in microseconds ($\mu$s) and energies in MeV. The rows are in the order Latin letters, Greek letters, and then accents and brackets. A Units entry of 1 means a pure number with no units, and n/a means an operator, a matrix, or a label.

Watch for these letters, which change meaning between notebooks:

- $A$, $B$: the amplitude and the offset of a fitted decay curve in four notebooks, and in `nuclei` $A$ is the number of nucleons.
- $b$: the shift of the readout in `readout_mitigation`, and the decay rate and the slope of a fitted line in `zero_noise_extrapolation`.
- $c$: the coherence in `noise_model` and the length of a block of fast noise in `dynamical_decoupling`.
- $e$: the error of a gate in `randomized_benchmarking` and `layer_fidelity`, and the average readout error in `readout_mitigation`. In $e^{-t/\tau}$ it is Euler's number.
- $k$: an index in most notebooks, the power of the stretched decay in `dynamical_decoupling`, and the kind of nucleon in `nuclei`.
- $N$, $n$: a number of shots, qubits, or CX gates, and in `nuclei` the neutron number. Each row below names the notebook.
- $p$: the error of a pulse in `dynamical_decoupling`, the decay rate per Clifford in `randomized_benchmarking` and `layer_fidelity`, and the error of a CX gate in `zero_noise_extrapolation`.
- $Z$: the Pauli operator everywhere, and in `nuclei` also the proton number.
- $\gamma$: the half-width of the Lorentzian distribution of the slow frequency offsets in `benchmarking` and `dynamical_decoupling`, and the damping probability in `noise_model`. In Unit 1 it is a global phase, and in Units 2 and 3 the QAOA cost angle.
- $\lambda$: the noise factor in `zero_noise_extrapolation` and the dephasing probability in `noise_model`. In Units 1 to 3 it is the penalty weight.
- $\sigma$: the spread of the fast-noise offsets in `dynamical_decoupling`, and a standard error in `benchmarking`, `readout_mitigation`, and `zero_noise_extrapolation`.

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $A$, $B$ (decay fits) | the amplitude and the offset of a fitted decay curve, as in $A\,e^{-t/\tau} + B$ and $A\,p^m + B$. They absorb the preparation and readout errors. In `layer_fidelity`, $B$ is the floor $1/d$ | 1 | [benchmarking](notebooks/benchmarking.ipynb), [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb), [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $A$ (nuclei) | the number of nucleons of the nucleus, $A = Z + N$ | 1 | [nuclei](notebooks/nuclei.ipynb) |
| $A_i$, $P_j$ | the Kraus operators of amplitude damping ($A_0$, $A_1$) and of phase damping ($P_0$, $P_1$). The noise model uses the four products $P_jA_i$ | n/a | [noise_model](notebooks/noise_model.ipynb) |
| $a$, $b$ (readout) | the attenuation and the shift of the readout in $\langle Z\rangle_m = a z + b$, with $a = 1 - p_{01} - p_{10}$ and $b = p_{10} - p_{01}$ | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $a_k$ | the attenuation of qubit $k$ under the twirl | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $b$ (zero-noise extrapolation) | the decay rate in $\langle ZZ\rangle = \cos\theta\,e^{-b\lambda}$, with $b = -N\ln(1-p)$. In the least-squares weights, $b$ is the slope of the fitted line | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $C$ | the confusion matrix: the entry in row $i$ and column $j$ is the probability to read $i$ when the qubit holds $j$ | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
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
| $K_i$, $K_i^\dagger$ | a Kraus operator and its conjugate transpose | n/a | [noise_model](notebooks/noise_model.ipynb) |
| $k$ (dynamical decoupling) | the number of a piece of the idle time, and the power of the stretched decay $A\,e^{-(t/\tau)^k} + B$ | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $k$ (gate counts) | the number of gates in a Clifford (`randomized_benchmarking`) or of CX gates in a two-qubit Clifford (`layer_fidelity`) | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $k$ (nuclei) | the kind of a nucleon: proton or neutron, spin up or down | n/a | [nuclei](notebooks/nuclei.ipynb) |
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
| $P(0)$, $P(1)$, $P_m$ | the probabilities to read 0 and 1, and the same probabilities as the readout reports them (subscript $m$ for measured). In `benchmarking`, $P(t)$ is the probability that a qubit is still in $\lvert1\rangle$ after a time $t$ | 1 | [benchmarking](notebooks/benchmarking.ipynb), [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $p$ (dynamical decoupling) | the error of a pulse: the probability that it replaces the qubit by a random state (`pulse_error`) | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $p$ (randomized benchmarking, layer fidelity) | the decay rate per Clifford: the fraction of the signal that survives one Clifford | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb) |
| $p$ (zero-noise extrapolation) | the depolarizing error of each CX gate, 1% | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $p_0$, $p_1$ | the populations, the diagonal entries of $\rho$: the probabilities of reading 0 and 1 | 1 | [noise_model](notebooks/noise_model.ipynb) |
| $p_{01}$, $p_{10}$ | the probability to read 1 when the qubit holds 0, and to read 0 when it holds 1 | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $q$ | the probability that each qubit is read wrongly, in a suggestion of What to try next | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $R$ | the number of randomizations of a twirled run | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $r$ | the error per Clifford, $(1-p)/2$ for one qubit (`randomized_benchmarking`), and the average error $(1-p)(d-1)/d$ (`layer_fidelity`) | 1 | [randomized_benchmarking](notebooks/randomized_benchmarking.ipynb), [layer_fidelity](notebooks/layer_fidelity.ipynb) |
| $S_{xx}$ | the sum $\sum_i (x_i - \bar x)^2$ in the least-squares weights | 1 | [zero_noise_extrapolation](notebooks/zero_noise_extrapolation.ipynb) |
| $s_k$ | the sign of piece $k$ of the idle time: $+1$ before the first pulse, $-1$ after it, and so on | 1 | [dynamical_decoupling](notebooks/dynamical_decoupling.ipynb) |
| $T_1$, $T_2$, $T_2^*$ | the decay times of the bit (T1), of the phase with an echo (T2), and of the phase in a Ramsey experiment (T2\*) | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $T_\varphi$ | the pure dephasing time, $1/T_\varphi = 1/T_2 - 1/(2T_1)$ | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $t$ | a time: a delay, an idle time, or the duration of one step of the noise model | $\mu$s | [benchmarking](notebooks/benchmarking.ipynb) |
| $t_{pq}$ | the entries of the kinetic matrix of the deuteron notebook | MeV | [nuclei](notebooks/nuclei.ipynb) |
| $v$ | a true expectation value, which the simulated readout reports as $0.94\,v + 0.02$ | 1 | [benchmarking](notebooks/benchmarking.ipynb) |
| $z$ | the true $\langle Z\rangle$, before the readout error | 1 | [readout_mitigation](notebooks/readout_mitigation.ipynb) |
| $\alpha$, $\beta$ | the two amplitudes of a pure state $(\alpha, \beta)^T$ | 1 | [noise_model](notebooks/noise_model.ipynb) |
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
