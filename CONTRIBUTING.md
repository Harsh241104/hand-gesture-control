# Contributing

Thanks for your interest in improving Hand Gesture Mouse Control. Bug reports,
documentation fixes, and focused code improvements are welcome.

## Set up a development environment

Use Python 3.13 (the version used by CI) and create a virtual environment from
the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

On macOS or Linux, activate the environment with:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run checks

Before submitting changes, run the tests and the same lint and formatting
checks used by CI:

```bash
python -m pytest
ruff check .
ruff format --check .
```

Tests should not require a webcam or generate real mouse input. Add or update
focused tests when changing gesture classification or mouse-controller logic.

## Submit a change

1. Keep each change focused and update the README or architecture docs when
   behavior or setup instructions change.
2. Open a pull request against `main`.
3. Describe what changed and why, and include the checks you ran.
