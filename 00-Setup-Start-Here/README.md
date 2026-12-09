# Setup: start here

**Before you start.** This folder assumes only that you can run a Python program. It assumes no knowledge of Python environments, Git, or quantum computing. You type each command in a terminal, and the [Glossary of terms](#glossary-of-terms) explains each environment word that the steps use. An *option*, such as `--hardware`, is a word that you add after a command to change what it does. Option A, B, and C of the root README are not command options: they are the three setup paths.

After this folder you can:

- check that your Python environment has everything that the course needs,
- save your IBM Quantum token on your computer and check that it works, and
- run a test circuit on the Aer simulator and, when you choose, on IBM hardware.

This folder holds the scripts that prepare and test your computer for the course. Run them in the order below the first time. The Setup section of the [root README](../README.md#setup) gives the full steps, the three environment options, and how to get an IBM Quantum token.

1. `00_bootstrap_linux_mac.sh` or `00_bootstrap_windows.ps1`: installs `uv` if it is missing, builds the Python environment, and checks the install.
2. `01_check_install.py`: checks the Python version and the Qiskit, Qiskit IBM Runtime, and Qiskit Aer packages.
3. `02_save_token.py`: saves your IBM Quantum API token on your computer.
4. `03_check_token.py`: confirms that the saved token works and lists the instances you can use.
5. `04_test_quantum.py`: builds a Bell state and runs it on the Aer simulator. Run it once with no options to check the simulator. Then run it again with `--hardware` to also run the same circuit on IBM hardware. On hardware, it saves the job ID when it submits the job.
6. `05_retrieve_job.py`: fetches the result of an earlier hardware job, by job ID or the most recent one.
7. `06_test_notebook.ipynb`: checks that Jupyter works and runs a Bell state and a three-qubit state similar to the Bell state on the simulator. Its last section runs on IBM hardware only when you set `USE_HARDWARE = True` in its Setup cell.

The helper file `_job_state.py` saves the job ID of a hardware run in script 04, notebook 06, Unit 1, or the six Sampler notebooks and scripts of Unit 2, and script 05 reads it. You do not run it.

Run each Python script from the repo root, for example `uv run 00-Setup-Start-Here/01_check_install.py`. To save a token, run `uv run 00-Setup-Start-Here/02_save_token.py --name default` and paste your key at the hidden prompt, or use `--from-file`. The hidden prompt shows no characters, even when you paste.

If a hardware job waits in the queue for a long time, stop the script or the notebook and use script 05 later. The job keeps running on the IBM servers.

## Use a retrieved result in a notebook

Read this section after [Unit 1, Notebook 00](../01-Building-Blocks/notebooks/00_Bits_and_Basis_States.ipynb), which defines PUB, Sampler, and the Execution and Analysis sections of a notebook.

To use a retrieved result in a notebook, do not run the notebook on hardware again, because that submits a new job. Script 05 prints the result of every PUB in the job, in the order of submission. For a Unit 1 notebook, run every cell up to the end of the Execution section with the default simulator setting. Then click the last cell of the Execution section and click the `+` button in the notebook toolbar, which adds a new cell below it. In the new cell, write the code below, with the job ID that the notebook printed when it submitted the job. The most recent ID is also saved in `00-Setup-Start-Here/.last_job.json`, a hidden file, because its name starts with a dot.

```python
from qiskit_ibm_runtime import QiskitRuntimeService

results[SETTINGS.backend] = QiskitRuntimeService(name=SETTINGS.name).job("<job ID>").result()
```

Notebooks 09 and 10 submit a Sampler job and an Estimator job. In those notebooks, write `sampler_results` or `estimator_results` in place of `results`, to match the job. Run the new cell, then run the cells of the Analysis section. They now show the hardware result after the simulator result.

## Simulator or hardware

Script 04 and notebook 06 run on the Aer simulator by default, like every script and notebook of the course that runs circuits. In notebook 06, set `USE_HARDWARE = True` in the Setup cell to also run its last section on IBM hardware. For script 04, add `--hardware`. The option `--backend NAME` names the device, and it has no effect without `--hardware`.

A *seed* is a number that fixes the random choices of the simulator. With the same seed (`SEED = 1` in the notebook, `--seed` in the script, default 1), you get the same counts every time you run the script, or run the notebook from the top. A hardware run is never reproducible by seed, because the device gives slightly different results from run to run.

## Glossary of terms

Quantum and Qiskit terms that this folder uses, such as shot, counts, PUB, Sampler, and Bell state, are defined in the [Unit 1 glossary](../01-Building-Blocks/README.md#glossary-of-terms).

| Term | Definition | First use |
|---|---|---|
| API | Application programming interface: a set of commands through which one program uses another program or service. This course uses the word in API key and API token, other names for the token. | [Root README, Setup](../README.md#setup) |
| backend | The program or machine that runs your circuits: a simulator on your computer, or an IBM quantum computer, such as `ibm_rensselaer` on campus. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| cell | One block of text or code in a notebook. You run a code cell with Shift+Enter. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| CRN | Cloud Resource Name: the unique ID of an IBM instance. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| environment | One Python installation together with the set of packages that it can import. This course keeps its environment in the `.venv/` folder. | [Root README, Setup](../README.md#setup) |
| instance | A named allocation of IBM quantum computer time that your account can use. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| job | One submission of circuits to a backend, in one request. A job ID identifies it, so you can get its result later. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| kernel | The Python process that Jupyter starts to run the code of one open notebook. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| lockfile | A file that lists the exact version of every package, so every computer installs the same versions. This course uses `uv.lock`. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| notebook | A file of text and code cells that Jupyter opens in your web browser. Notebook files end in `.ipynb`. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| option | A word that you add after a command to change what it does, such as `--hardware` or `--overwrite`. Option A, B, and C of the root README are not command options: they are the three setup paths. Option 1 and 2 of the root README are the two ways to get the repo. | [Before you start](#setup-start-here) |
| package | A library of Python code that you install by name, such as Qiskit. | [Root README, Setup](../README.md#setup) |
| pin | To fix the exact version of each package, so that every computer installs the same set. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| queue | The waiting list of jobs for one quantum computer. A job runs when the jobs ahead of it finish. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| repo root | The top folder of the repository: the folder that holds `README.md` and `pyproject.toml`. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| repository | The folder of all the files of a project. Git, a tool that tracks changes to files, records the history of the repository. Also called repo. | [Root README, About this course](../README.md#about-this-course) |
| seed | A number that fixes the random choices of the simulator, so the same seed gives the same counts when you run the script, or run the notebook from the top. | [Simulator or hardware](#simulator-or-hardware) |
| shell history | The list of your earlier commands that the terminal saves. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| simulator | A program that computes, on an ordinary computer, the results that a quantum computer would give. This course uses the Aer simulator. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| terminal | A window where you type commands and read their text output. On Windows, this course uses PowerShell as the terminal. | [Root README, Getting This Repo](../README.md#getting-this-repo-new-to-gitgithub) |
| token | A secret access key that lets your code use the quantum computers of IBM. Also called API key. | [Root README, Setup](../README.md#setup) |
| WSL | Windows Subsystem for Linux: a part of Windows that runs a Linux distribution inside Windows. In WSL, follow the Linux steps of the root README. | [Root README, Getting This Repo](../README.md#getting-this-repo-new-to-gitgithub) |

## Glossary of symbols

This folder introduces no mathematical symbols, and the ket notation in `06_test_notebook.ipynb`, such as |00⟩, is defined in the [Unit 1 glossary of symbols](../01-Building-Blocks/README.md#glossary-of-symbols).
