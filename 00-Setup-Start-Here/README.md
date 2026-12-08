# Setup: start here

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
