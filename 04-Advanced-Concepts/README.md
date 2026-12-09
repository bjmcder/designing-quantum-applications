# Unit 4: Advanced concepts (optional)

By the end of this unit you will be able to measure how long a qubit keeps its state, fit the decay curve, and predict a circuit result from the fitted times. You will also be able to compare ways to reduce the error in a measured result, and to run a variational energy calculation for a small nucleus. The notebooks run on the simulator on your own computer, and each can also run on `ibm_rensselaer`. Units 1 to 3 do not depend on this unit, so you can skip it.

## Before you start

The notebooks assume Unit 1 (in particular the Estimator, expectation values, and Pauli operators) and Python with NumPy. Notation follows the table in the [Unit 1 README](../01-Building-Blocks/README.md#glossary-of-symbols). The `nuclei` notebook also assumes the `deuteron` and `hydrogen-molecule` notebooks in `03-Applications/notebooks`. Each notebook starts with a *Prerequisites* line that links to the earlier notebooks it builds on. The notebooks fit curves with SciPy and explain each fit where it appears.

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
- A Terms table at the end: every notebook except nuclei.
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

The seed fixes every random choice on the simulator: the shot noise, the random gate sequences of `randomized_benchmarking` and `layer_fidelity`, the coin tosses of `readout_mitigation`, the noise realizations of `dynamical_decoupling`, and the starting angles and the transpiler choices of `nuclei`. The `dynamical_decoupling`, `readout_mitigation`, and `zero_noise_extrapolation` runs draw from one generator made from `SEED`, and their notebooks pass that generator to every call, so a repeated run in the notebook gets new noise. The other runs start their own generator from `SEED`, so a notebook and its script with the same settings draw the same numbers. `noise_model` needs no seed, because it computes the density matrices exactly, with no random choice.

## Where each term is defined

Each notebook except nuclei ends with a Terms table. The nuclei notebook defines its terms in the text. The notebook listed here defines the term first within this unit. Some terms were first defined in Units 1 to 3 and are restated here with a link: readout ([Unit 1, Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb)); second quantization and correlation energy (Unit 3, [hydrogen-molecule](../03-Applications/notebooks/hydrogen-molecule.ipynb)); qubit mapping and ansatz (Unit 3, [deuteron](../03-Applications/notebooks/deuteron.ipynb) and hydrogen-molecule); orbital ([Unit 1, Notebook 11](../01-Building-Blocks/notebooks/11_Fermions.ipynb)); and penalty ([Unit 1, Notebook 03](../01-Building-Blocks/notebooks/03_Encodings.ipynb)).

| Term | Notebook |
|---|---|
| calibration page, T1, T2\*, T2, Ramsey experiment, Hahn echo, detuning | benchmarking |
| Kraus operator, density matrix, amplitude damping, pure dephasing, idle gate | noise_model |
| idle, phase error, frequency offset, pulse, dynamical decoupling, XY4, CPMG | dynamical_decoupling |
| gate fidelity, survival probability, Clifford, error per Clifford, interleaved RB | randomized_benchmarking |
| link, layer, crosstalk, layer fidelity, process fidelity, error per layered gate | layer_fidelity |
| readout, bias, confusion matrix, Pauli twirling, TREX | readout_mitigation |
| ideal, unmitigated and mitigated value, noise factor, gate folding, Richardson extrapolation | zero_noise_extrapolation |
| second quantization, orbital, mapping, ansatz, penalty, binding energy, correlation energy | nuclei |
