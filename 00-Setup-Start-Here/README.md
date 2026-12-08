# Setup: start here

**Before you start.** This folder assumes only that you can run a Python program. It assumes no knowledge of Python environments, Git, or quantum computing. The [Glossary of terms](#glossary-of-terms) explains each setup word that the steps use.

This folder holds the scripts that prepare and test your computer for the course. Run them in the order below the first time. The Setup section of the [root README](../README.md#setup) gives the full steps, the three environment options, and how to get an IBM Quantum token.

1. `00_bootstrap_linux_mac.sh` or `00_bootstrap_windows.ps1`: installs `uv` if it is missing, builds the Python environment, and checks the install.
2. `01_check_install.py`: checks the Python version and the Qiskit, Qiskit IBM Runtime, and Qiskit Aer packages.
3. `02_save_token.py`: saves your IBM Quantum API token on your computer.
4. `03_check_token.py`: confirms that the saved token works and lists the instances you can use.
5. `04_test_quantum.py`: builds a Bell state and runs it on the Aer simulator. Run it once with no options to check the simulator. Then run it again with `--hardware` to also run the state on IBM hardware. On hardware, it saves the job ID when it submits the job.
6. `05_retrieve_job.py`: fetches the result of an earlier hardware job, by job ID or the most recent one.
7. `06_test_notebook.ipynb`: checks that Jupyter works and runs a Bell state and a three-qubit GHZ state on the simulator. Its last section runs on IBM hardware only when you set `USE_HARDWARE = True` in its Setup cell.

The helper file `_job_state.py` stores job IDs for scripts 04 and 05. You do not run it.

Run each Python script from the repo root, for example `uv run 00-Setup-Start-Here/01_check_install.py`. To save a token, run `uv run 00-Setup-Start-Here/02_save_token.py --name default` and paste your key at the hidden prompt, or use `--from-file`.

If a hardware job waits in the queue for a long time, stop the script and use script 05 later. The job keeps running on the IBM servers.

To use a retrieved result in a notebook, do not run the notebook on hardware again, because that submits a new job. Script 05 prints the result of every PUB in the job, in the order of submission. For a Unit 1 notebook, run every cell up to the end of the Execution section with the default simulator setting. Then add a new cell at the end of the Execution section, with the job ID that the notebook printed when it submitted the job (the most recent ID is also saved in `00-Setup-Start-Here/.last_job.json`):

```python
from qiskit_ibm_runtime import QiskitRuntimeService

results[SETTINGS.backend] = QiskitRuntimeService(name=SETTINGS.name).job("<job ID>").result()
```

Notebooks 09 and 10 submit a Sampler job and an Estimator job. In those notebooks, write `sampler_results` or `estimator_results` in place of `results`, to match the job. Run the new cell, then run the cells of the Analysis section. They now show the hardware result after the simulator result.

## Simulator or hardware

Script 04 and notebook 06 run on the Aer simulator by default, like every script and notebook of the course. In notebook 06, set `USE_HARDWARE = True` in the Setup cell to also run its last section on IBM hardware. For script 04, add `--hardware`. The option `--backend NAME` names the device, and it has no effect without `--hardware`.

A seed (`SEED = 1` in the notebook, `--seed` in the script, default 1) makes a simulator run give the same counts every time. A hardware run is never reproducible by seed, because the device gives slightly different results from run to run.

## Glossary of terms

| Term | Definition | First use |
|---|---|---|
| backend | The device that runs your circuits: a simulator on your computer, or a quantum computer at IBM such as `ibm_rensselaer`. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| CRN | Cloud Resource Name: the unique ID of an IBM instance. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| environment | One Python installation together with the set of packages that it can import. This course keeps its environment in the `.venv/` folder. | [Root README, Setup](../README.md#setup) |
| instance | A named allocation of IBM quantum computer time that your account can use. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| job | One batch of circuits that you submit to a backend in one request. A job ID identifies it, so you can get its result later. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| kernel | The Python process that Jupyter starts to run the code of one open notebook. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| lockfile | A file that lists the exact version of every package, so every computer installs the same versions. This course uses `uv.lock`. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| package | A library of Python code that you install by name, such as Qiskit. | [Root README, Setup](../README.md#setup) |
| queue | The waiting list of jobs for one quantum computer. A job runs when the jobs ahead of it finish. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| repository | A folder of files whose history Git records. Also called repo. | [Root README, Getting This Repo](../README.md#getting-this-repo-new-to-gitgithub) |
| simulator | A program that computes, on an ordinary computer, the results that a quantum computer would give. This course uses the Aer simulator. | [Root README, Option A](../README.md#option-a-local-installation-with-uv) |
| terminal | A window where you type commands and read their text output. PowerShell is the terminal of Windows. | [Root README, Getting This Repo](../README.md#getting-this-repo-new-to-gitgithub) |
| token | A secret access key that lets your code use the quantum computers of IBM. Also called API key. | [Root README, Setup](../README.md#setup) |

## Glossary of symbols

Unit 00 introduces no mathematical symbols, and the ket notation in `06_test_notebook.ipynb`, such as |00⟩, is defined in the [Unit 1 notation table](../01-Building-Blocks/README.md#notation).
