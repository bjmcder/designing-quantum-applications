# Designing Quantum Applications

Course Code: MANE-4960

Semester: Fall 2026

Instructor: Brian McDermott

## About this course

This course teaches you to design applications for quantum computers, using
Python and Qiskit. You need Python and basic linear algebra. No physics is
assumed. The repository has five folders. Each folder has a README with a
glossary of the terms and symbols that its unit defines:

| Folder | Content | Glossaries |
|---|---|---|
| [`00-Setup-Start-Here/`](00-Setup-Start-Here/README.md) | Scripts that set up and test your environment | [Terms](00-Setup-Start-Here/README.md#glossary-of-terms), [symbols](00-Setup-Start-Here/README.md#glossary-of-symbols) |
| [`01-Building-Blocks/`](01-Building-Blocks/README.md) | Unit 1: bits, operators, and the quantum ingredients, one notebook at a time. Notebook 00 defines the terms that Setup uses, such as shot, backend, PUB, and Sampler. | [Terms](01-Building-Blocks/README.md#where-each-term-is-defined), [symbols](01-Building-Blocks/README.md#notation) |
| [`02-Assembling/`](02-Assembling/README.md) | Unit 2: quantum algorithms built from the Unit 1 pieces | [Terms](02-Assembling/README.md#where-each-term-is-defined) |
| [`03-Applications/`](03-Applications/README.md) | Unit 3: applications, such as molecules and protein folding | [Terms](03-Applications/README.md#where-each-term-is-defined) |
| [`04-Advanced-Concepts/`](04-Advanced-Concepts/README.md) | Unit 4: optional notebooks on noise and error mitigation | [Terms](04-Advanced-Concepts/README.md#where-each-term-is-defined) |

Every script and notebook runs on the Aer simulator on your own computer
unless you turn on its one hardware switch: the option `--hardware` for a
script, or the hardware setting in the Setup cell of a notebook.

## Getting This Repo (New to Git/GitHub?)

The setup steps below assume you have a local copy of this repo. A
*repository* (repo for short) is a folder of files whose history Git records.
If you have
never used Git or GitHub before, this section explains what that means and how
to do it.

**Option 1: Download a ZIP (simplest, no Git required)**

1. On the GitHub page for this repo, click the green **Code** button, then
   **Download ZIP**.
2. Unzip it somewhere on your computer (for example, your Documents folder).
3. Open a terminal (macOS/Linux) or PowerShell (Windows) and `cd` into the
   unzipped folder. A *terminal* is a window where you type commands and read
   their text output. PowerShell is the terminal of Windows. The folder name can differ from `F2026`, for example
   `F2026-main`. Then continue to the [Setup](#setup) steps below.

**Note:** You cannot easily pull updates with this option. When the repo
changes during the semester, download the latest version again.

**Option 2: Clone with Git (recommended, lets you pull updates)**

1. **Install Git**, if you do not already have it:
   - macOS: install [Xcode Command Line Tools](https://developer.apple.com/xcode/resources/)
     (`xcode-select --install`) or install via [Homebrew](https://brew.sh/):
     `brew install git`.
   - Linux: `sudo apt install git` (Debian/Ubuntu) or your distro's
     equivalent.
   - Windows: install [Git for Windows](https://git-scm.com/download/win).
     It also installs "Git Bash", a terminal that you can use for the rest of
     these instructions.
   - WSL: same as Linux, inside your WSL distro.
2. **Clone the repo.** Open a terminal, navigate to wherever you want the
   folder to live (for example, `cd ~/Documents`), then run:
   ```
   git clone <repo-url>
   ```
   Use the URL from the green **Code** button on the GitHub page: copy the
   HTTPS link. This command creates a folder with a full copy of the repo,
   including its history.
3. **Move into the folder** before you continue to the [Setup](#setup) steps
   below. The folder name is the name of the repo:
   ```
   cd F2026
   ```
4. **Pulling updates later:** if changes are pushed to the repo during the
   semester, get them by running this from inside the folder:
   ```
   git pull
   ```

This class does not require any other knowledge of Git. Git is a powerful tool
for tracking complex projects, though. To learn more, start with GitHub's
[Git and GitHub basics guide](https://docs.github.com/en/get-started/quickstart).

## Setup

You need a working Python environment with Qiskit. A Python *environment* is
one Python installation together with the set of packages that it can import.
A *package* is a library of Python code that you install by name, such as
Qiskit. Choose one of the three options below. Whichever option you choose,
you also need an IBM Quantum API *token*: a secret access key that lets your
code use the quantum computers of IBM. Follow
steps 4 and 5 of Option A to get and save it.

### Option A: Local Installation With `uv`

This repo uses [`uv`](https://docs.astral.sh/uv/) to pin an identical set of
package versions that give a consistent experience on Windows, macOS, Linux,
and Windows Subsystem for Linux (WSL).

**Shortcut:** a bootstrap script does steps 1 to 3 below (install `uv`, sync
the environment, verify the install). From the repo root, run:
```
# macOS / Linux / WSL
bash 00-Setup-Start-Here/00_bootstrap_linux_mac.sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -File 00-Setup-Start-Here\00_bootstrap_windows.ps1
```
You can run the script again at any time. To run each step yourself, or to
see what the script does, follow steps 1 to 3 manually.

1. **Install `uv`** (one-time, skip if you already have it):
   - macOS / Linux / WSL:
     ```
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
   - Windows (PowerShell):
     ```
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```
   - Or, if you already have Python: `pip install uv`

2. **Set up the environment.** From the repo root, run:
   ```
   uv sync
   ```
   This downloads the exact Python version and package versions pinned in
   `pyproject.toml`/`uv.lock` (Qiskit, Qiskit IBM Runtime, Qiskit Aer,
   JupyterLab, and others) into a local `.venv/` folder. The file `uv.lock`
   is the *lockfile*: a file that lists the exact version of every package,
   so every computer installs the same versions. You do not need a
   manual `pip install`, and nothing is installed system-wide.

3. **Verify the install:**
   ```
   uv run 00-Setup-Start-Here/01_check_install.py
   ```
   All checks print `[OK]`. If a check fails, run `uv sync` again and repeat
   the step before you ask for help.

4. **Save your IBM Quantum API token:**
   - Follow the instructions at [RPI Quantum Computing](https://foci.rpi.edu/computing-resources/rpi-quantum-computing) to set up your access to the IBM quantum platform.
   - Log in to your IBM Quantum dashboard and create an API key ([instructions here](https://quantum.cloud.ibm.com/docs/en/guides/save-credentials)).
   - Either **copy** the key, or use the dashboard's **Download** option, which
     saves a credentials file named `apikey.json`.

   Then save it locally with whichever matches what you did above:
   ```
   # If you copied the key, run this and paste it at the hidden prompt
   uv run 00-Setup-Start-Here/02_save_token.py --name default

   # If you downloaded apikey.json, point the script at it directly
   uv run 00-Setup-Start-Here/02_save_token.py --from-file ~/Downloads/apikey.json
   ```
   The script saves your credentials to `~/.qiskit/qiskit-ibm.json`. With no
   token option, the script asks for the key at a hidden prompt. The prompt
   keeps your key out of your shell history, so do not type it with
   `--token`.
   The script never copies `apikey.json` into this repo, and Git ignores the
   file if you download it here by mistake.

   WARNING: Do not share your API key, and do not commit it to a version
   control repository such as Git. Anyone with the key can use your account.

5. **Verify the token and check your instance:**
   ```
   uv run 00-Setup-Start-Here/03_check_token.py
   ```
   This connects with the credentials you just saved and lists every
   instance you have access to.

   An *instance* is a named allocation of IBM quantum computer time that your
   account can use. If you have more than one instance (for example, a
   personal instance and the instance for this class), this list shows the
   name of each one. Write down the name of the class instance. Then run
   `02_save_token.py` again with that name, to make it your default:
   ```
   uv run 00-Setup-Start-Here/02_save_token.py --instance "<class instance name>" --overwrite
   ```
   The `--instance` option accepts a Cloud Resource Name (CRN, the unique ID
   of an instance) or a display name. The script looks up a display name and
   resolves it. The option `--set-as-default` is a different option: it picks
   a default saved account when you saved more than one account under
   different `--name` values.

   Then run `uv run 00-Setup-Start-Here/03_check_token.py` again. Make sure
   that the class instance is now marked as the default.

6. **Run a test circuit, first on the simulator and then on hardware:**
   ```
   uv run 00-Setup-Start-Here/04_test_quantum.py
   ```
   The script builds a Bell state (a two-qubit entangled state, defined in
   Unit 1, Notebook 10) and runs it on a local, noiseless Aer simulator. A
   *simulator* is a program that computes, on an ordinary computer, the
   results that a quantum computer would give. This
   check needs no token and finishes in a few seconds. Each run uses 10,000
   shots (repeated runs of the circuit).

   Then run the same circuit on the IBM hardware backend of the class. A
   *backend* is the device that runs your circuits: a simulator on your
   computer, or a quantum computer at IBM such as `ibm_rensselaer`.
   ```
   uv run 00-Setup-Start-Here/04_test_quantum.py --hardware
   ```
   The script runs the circuit on Aer again, then on the hardware.

   The script sends the circuit as a *job*: one batch of circuits that you
   submit to a backend in one request, with a job ID that identifies it. The
   job then waits in the *queue*, the waiting list of jobs for one quantum
   computer. The queue can be long. If the script loses its connection while
   it waits, or if you close your laptop, the job continues to run on the
   servers of IBM. Get the result later. Do not submit the job again:
   ```
   uv run 00-Setup-Start-Here/05_retrieve_job.py
   ```

7. **Run notebooks:**
   ```
   uv run jupyter lab
   ```
   Jupyter runs the code of each open notebook in a *kernel*: a Python
   process that Jupyter starts for that notebook. With `uv run jupyter lab`,
   the kernel uses the environment of this project.

The command `uv run <script>.py` runs the script inside the pinned environment
of this project. You do not need to activate anything. To activate the
environment in the usual way, use the standard `.venv/` folder that `uv sync`
creates. In bash (macOS/Linux/WSL), run `source .venv/bin/activate`. In
PowerShell (Windows), run `.venv\Scripts\activate`.

### Option B: Preconfigured cloud environment

If you prefer not to install anything locally, use the preconfigured cloud
environment. It has all the required packages installed. The instructor gives
details on how to access it in class. You still need to save your IBM Quantum
API token (steps 4 and 5 of Option A).

### Option C: Bring your own environment

If you already have a Python setup that you like (conda, plain `venv`) and do
not want to use `uv`, install from the exported list of pinned dependencies:
```
pip install -r requirements.txt
```
`requirements.txt` comes from the same lockfile as the `uv` path, so you get
the same tested versions. Then run
`python 00-Setup-Start-Here/01_check_install.py` (or `python3`, depending on
your setup). Make sure that all checks print `[OK]` before class. Do steps 4
and 5 of Option A to save your IBM Quantum API token, and replace `uv run` with
`python` in those commands.

## Scripts

All scripts are in [`00-Setup-Start-Here/`](00-Setup-Start-Here/). Run them in
order the first time:

- [`00_bootstrap_linux_mac.sh`](00-Setup-Start-Here/00_bootstrap_linux_mac.sh) /
  [`00_bootstrap_windows.ps1`](00-Setup-Start-Here/00_bootstrap_windows.ps1):
  one-step setup for Option A. The script installs `uv` if it is missing, runs
  `uv sync`, and runs `01_check_install.py` to check the result.
- [`01_check_install.py`](00-Setup-Start-Here/01_check_install.py): checks
  that your environment has compatible versions of Qiskit, Qiskit IBM
  Runtime, and Qiskit Aer. It also runs a test circuit to check the simulator.
- [`02_save_token.py`](00-Setup-Start-Here/02_save_token.py): saves your IBM
  Quantum API token locally, so that `QiskitRuntimeService()` can find it
  automatically.
- [`03_check_token.py`](00-Setup-Start-Here/03_check_token.py): connects with
  the saved token to check that it works. It lists every instance that you can
  use, and shows which one is your default.
- [`04_test_quantum.py`](00-Setup-Start-Here/04_test_quantum.py): builds a Bell
  state and runs it on the Aer simulator. With `--hardware`, it also runs the
  state on real IBM hardware. It shows
  named registers, named circuits, PUBs (a primitive unified bloc is the unit of
  work that you send to a Sampler), samplers, job submission and retrieval, and
  post-processing. On hardware, it saves the job ID locally as soon as the
  job is submitted, so a lost connection does not lose the job.
- [`05_retrieve_job.py`](00-Setup-Start-Here/05_retrieve_job.py): gets the
  result of a hardware job that you submitted earlier, by job ID or (by
  default) the most recent job. It does not submit the job again.
- [`06_test_notebook.ipynb`](00-Setup-Start-Here/06_test_notebook.ipynb): a
  notebook that checks that Jupyter works in your environment. It runs on the
  Aer simulator. Its last section runs on IBM hardware only when you set
  `USE_HARDWARE = True` in its Setup cell.
- `_job_state.py`: a helper module that saves job IDs. Scripts 04 and 05 use
  it. You do not run it.

## License

Source code in this repository is licensed under the [MIT License](LICENSE).
All other course materials (slides, notes, problem sets, etc.) are licensed
under [CC BY 4.0](LICENSE-CONTENT).
