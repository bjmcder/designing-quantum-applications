"""Plumbing shared by the Unit 1 notebooks and scripts.

This file is not a lesson. It only answers one question: "where do I run?"
Each notebook or script asks for a list of *targets* (the Aer simulator, plus
IBM hardware if you ask for it) and then runs the same steps against each
one. A notebook asks with `use_hardware=True` in its SETTINGS cell, and a
script asks with the --hardware option. Both are off by default.

It also makes simulator runs reproducible. Each notebook and script has one
constant SEED and makes one random generator from it: a notebook with
``rng = np.random.default_rng(SETTINGS.seed)``, where ``SETTINGS.seed`` is
SEED, and a script with ``np.random.default_rng(args.seed)``, where --seed
defaults to SEED. The simulator's Sampler takes a fresh seed from that
generator on every call, and its Estimator takes one for every PUB. So a
second run prints the same numbers, while two calls in one run, or two PUBs
in one Estimator call, still get different random noise. The transpiler
needs no seed on the simulator, because the simulator has no qubit
connections to route around. A run on hardware is never reproducible by
seed.

Everything that teaches a Qiskit concept stays in the notebooks and scripts
themselves so you can see it: the Encoding, Operator, Execution, and Analysis
steps of the recipe.

A note on reading results: Qiskit prints bitstrings with qubit 0 on the
*right*. The counts key "01" means qubit 1 = 0 and qubit 0 = 1.
"""

import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from qiskit.primitives import PrimitiveResult
from qiskit.primitives.containers.estimator_pub import EstimatorPub
from qiskit.primitives.primitive_job import PrimitiveJob
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2 as AerEstimator
from qiskit_aer.primitives import SamplerV2 as AerSampler
from qiskit_ibm_runtime import EstimatorV2 as RuntimeEstimator
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_ibm_runtime import SamplerV2 as RuntimeSampler

# "00-Setup-Start-Here" has hyphens, so it cannot be imported as a package.
# Put it on the import path and import the helper file directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00-Setup-Start-Here"))
from _job_state import DEFAULT_POLL_INTERVAL, save_last_job, wait_for_job

logging.basicConfig(
    level=logging.WARNING, format="[%(levelname)-8s] %(name)s: %(message)s"
)
logging.getLogger("qiskit_runtime_service").setLevel(logging.ERROR)

DEFAULT_SHOTS = 4096
DEFAULT_PRECISION = 0.02
DEFAULT_BACKEND = "ibm_rensselaer"
PREFERRED_INSTANCE = "MANE-4960-dedicated"
IGNORED_BACKEND_MESSAGE = (
    "Ignoring --backend: running on the Aer simulator. Add --hardware to use the device."
)


def child_seed(rng: np.random.Generator) -> int:
    """Draw one seed for one simulator call from the run's generator ``rng``."""
    return int(rng.integers(2**31 - 1))


class SeededSampler(AerSampler):
    """Aer SamplerV2 that takes a fresh seed from ``rng`` on every run() call.

    One fixed seed would repeat the same shots on every call. A fresh seed
    per call, drawn in program order, keeps the run reproducible and the calls
    independent.
    """

    def __init__(self, rng, *, default_shots=1024, options=None):
        super().__init__(default_shots=default_shots, options=options)
        self._rng = rng
        self._init_options = options

    def run(self, pubs, *, shots=None):
        # A new inner sampler per call fixes the seed now, in program order.
        inner = AerSampler(
            default_shots=self.default_shots,
            seed=child_seed(self._rng),
            options=self._init_options,
        )
        return inner.run(pubs, shots=shots)


class SeededEstimator(AerEstimator):
    """Aer EstimatorV2 that gives every PUB its own seed from ``rng``.

    The Aer Estimator draws its noise for each PUB from the one seed it is
    given, so one fixed seed would give two identical PUBs the same noise.
    A seed per PUB keeps them independent.
    """

    def __init__(self, rng, *, options=None):
        super().__init__(options=options)
        self._rng = rng

    def run(self, pubs, *, precision=None):
        if precision is None:
            precision = self.options.default_precision
        coerced = [EstimatorPub.coerce(pub, precision) for pub in pubs]
        self._validate_pubs(coerced)
        seeds = [child_seed(self._rng) for _ in coerced]
        job = PrimitiveJob(self._run_seeded, coerced, seeds)
        job._submit()
        return job

    def _run_seeded(self, pubs, seeds):
        results = []
        for pub, seed in zip(pubs, seeds):
            options = {
                "default_precision": self.options.default_precision,
                "backend_options": dict(self.options.backend_options),
                "run_options": {**self.options.run_options, "seed_simulator": seed},
            }
            results.append(AerEstimator(options=options)._run_pub(pub))
        return PrimitiveResult(results, metadata={"version": 2})


@dataclass
class Target:
    """A place to run circuits: the Aer simulator or an IBM backend.

    Attributes
    ----------
    label : str
        Short name used when printing results ("aer" or the backend name).
    backend
        What you transpile *for*. Pass it to ``generate_preset_pass_manager``.
    sampler
        A SamplerV2 that runs on this target.
    estimator
        An EstimatorV2 that runs on this target.
    hardware : bool
        True for real IBM hardware, False for the simulator.
    account_name : str
        Saved IBM account, stored with the job ID so it can be found later.
    poll_interval : int
        Seconds between status checks while waiting for hardware.
    """

    label: str
    backend: object
    sampler: object
    estimator: object
    hardware: bool = False
    account_name: str = ""
    poll_interval: int = DEFAULT_POLL_INTERVAL

    def wait(self, job):
        """Return a job's result, waiting if the job is on real hardware.

        Parameters
        ----------
        job
            The job returned by ``sampler.run`` or ``estimator.run``.

        Returns
        -------
        PrimitiveResult or None
            One entry per PUB you submitted, in order. None if you stopped
            waiting or the job failed. Callers should skip any later steps
            that depend on it.
        """
        if not self.hardware:
            return job.result()

        # Save the ID *before* waiting: the queue can be long and the job
        # keeps running on IBM's servers even if this script disconnects.
        # (05_retrieve_job.py prints every PUB result: Sampler counts or
        # Estimator values.)
        save_last_job(job.job_id(), self.backend.name, self.account_name)
        print(f"  submitted job {job.job_id()} on {self.label}, waiting...")
        try:
            return wait_for_job(job, self.backend, poll_interval=self.poll_interval)
        except KeyboardInterrupt:
            print(
                f"\nStopped waiting. Job {job.job_id()} is still running on "
                "IBM's servers."
            )
            return None
        except Exception as exc:  # noqa: BLE001
            # Either the job itself failed, or we lost contact with IBM.
            try:
                status = str(job.status())
            except Exception:  # noqa: BLE001
                status = None
            if status in ("ERROR", "CANCELLED"):
                print(f"\nJob {job.job_id()} ended with status {status}: {exc}")
            else:
                print(
                    f"\nLost connection: {exc}\nJob {job.job_id()} is probably "
                    "still running on IBM's servers."
                )
            return None


class _ScriptParser(argparse.ArgumentParser):
    """An ArgumentParser that settles --backend after parsing.

    --backend only names the device. Without --hardware it has no effect, and
    the parser says so in one line. With --hardware and no --backend, the
    device is DEFAULT_BACKEND.
    """

    def parse_args(self, args=None, namespace=None):
        parsed = super().parse_args(args, namespace)
        if not parsed.use_hardware:
            if parsed.backend is not None:
                print(IGNORED_BACKEND_MESSAGE)
        elif parsed.backend is None:
            parsed.backend = DEFAULT_BACKEND
        return parsed


def make_parser(description: str, *, seed: int) -> argparse.ArgumentParser:
    """Create the command-line options every script shares.

    Parameters
    ----------
    description : str
        Text shown at the top of ``--help`` (usually the script docstring).
    seed : int
        Default of --seed: the script's own SEED constant.

    Returns
    -------
    argparse.ArgumentParser
        A parser with --shots, --precision, --seed, --backend, --name,
        --hardware, and --poll-interval.
    """
    parser = _ScriptParser(
        description=description, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=DEFAULT_SHOTS,
        help=f"Shots per circuit for Sampler jobs (default: {DEFAULT_SHOTS}).",
    )
    parser.add_argument(
        "--precision",
        type=float,
        default=DEFAULT_PRECISION,
        help=(
            "Target standard error for Estimator jobs (default: "
            f"{DEFAULT_PRECISION}). On IBM hardware, smaller means more shots. "
            "On Aer there are no shots: it returns the exact value plus random "
            "noise of this size."
        ),
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=seed,
        help=(
            f"Seed of the random generator (default: {seed}). The same seed "
            "gives the same simulator results."
        ),
    )
    parser.add_argument(
        "--backend",
        default=None,
        help=(
            f"IBM backend to use with --hardware (default: {DEFAULT_BACKEND}). "
            "Without --hardware this option is ignored."
        ),
    )
    parser.add_argument(
        "--name", default="default", help="Saved account name (default: 'default')."
    )
    # The simulator is the default, as in the notebooks' SETTINGS cell, so a
    # script finishes in seconds. --hardware sets use_hardware to True.
    parser.add_argument(
        "--hardware",
        dest="use_hardware",
        action="store_true",
        help="Also run on IBM hardware (default: only the Aer simulator).",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=DEFAULT_POLL_INTERVAL,
        help=f"Seconds between hardware status checks (default: {DEFAULT_POLL_INTERVAL}).",
    )
    return parser


def _connect(backend_name: str, account_name: str):
    """Connect to an IBM backend, or return None (with a hint) on failure."""
    try:
        service = QiskitRuntimeService(name=account_name)
        backend = service.backend(backend_name)
    except Exception as exc:  # noqa: BLE001 - report connection failure
        print(f"Could not reach backend '{backend_name}': {exc}")
        print(
            "Check that 00-Setup-Start-Here/02_save_token.py has been run, and "
            "run 03_check_token.py to see which backends you can use. "
            "Pass a different backend with: --backend <name>"
        )
        return None

    print(f"Connected to {backend.name} ({backend.num_qubits} qubits)")

    # A different instance only means a longer queue, so warn but continue.
    # The active account stores a CRN (an ID), so look up its friendly name.
    active_crn = service.active_account()["instance"]
    active_instance = next(
        (i["name"] for i in service.instances() if i["crn"] == active_crn),
        active_crn,
    )
    if active_instance != PREFERRED_INSTANCE:
        print(
            f"** Note **  You are using instance '{active_instance}', not "
            f"'{PREFERRED_INSTANCE}'. Your job may wait longer in the queue."
        )
    return service, backend


def get_targets(args, rng: np.random.Generator) -> list[Target]:
    """Build the list of places to run: Aer first, then hardware if wanted.

    Parameters
    ----------
    args : object
        Any object with the attributes ``use_hardware``, ``backend``, ``name``,
        and ``poll_interval``: the parsed arguments of a script (built with
        ``make_parser``) or the ``SETTINGS`` namespace of a notebook.
    rng : numpy.random.Generator
        The run's one random generator, made from SEED. The simulator's
        Sampler and Estimator draw their seeds from it.

    Returns
    -------
    list[Target]
        Always starts with the noiseless Aer simulator. IBM hardware is
        appended only if hardware was asked for and the connection worked.
    """
    # AerSimulator is a "backend" like any other, so we can transpile for it
    # with exactly the same call we use for hardware. The simulator accepts
    # nearly any gate, so the transpiled circuit barely changes.
    targets = [
        Target(
            label="aer",
            backend=AerSimulator(),
            sampler=SeededSampler(rng),
            estimator=SeededEstimator(rng),
        )
    ]
    if not args.use_hardware:
        return targets

    connection = _connect(args.backend, args.name)
    if connection is not None:
        _, backend = connection
        targets.append(
            Target(
                label=backend.name,
                backend=backend,
                # mode=backend: each .run() call is its own independent job.
                sampler=RuntimeSampler(mode=backend),
                estimator=RuntimeEstimator(mode=backend),
                hardware=True,
                account_name=args.name,
                poll_interval=args.poll_interval,
            )
        )
    return targets


def banner(text: str) -> None:
    """Print a section heading."""
    print(f"\n{'=' * 72}\n{text}\n{'=' * 72}")
