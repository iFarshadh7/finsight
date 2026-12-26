# First Coding Session Checklist

## Before coding
- [ ] Check `python --version` (Python 3.11 or 3.12 recommended).
- [ ] Check `git --version`.
- [ ] Confirm PostgreSQL availability; database setup is not needed until the persistence milestone.
- [ ] Create the GitHub repository named `finsight` (public, if you want the project public from day one).
- [ ] Extract this starter package and open the folder in VS Code.

## First session
- [ ] Create `.venv`.
- [ ] Activate `.venv` in PowerShell.
- [ ] Upgrade pip.
- [ ] Install the initial requirements.
- [ ] Verify Python and pytest.
- [ ] Create the first small application package and test.
- [ ] Review the files together before the first commit.

## PowerShell commands

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python --version
pytest
```

If PowerShell blocks activation, use:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pytest
```

Do not install every optional ML/MLOps package at the start. Add dependencies only when the corresponding milestone begins. On a 4 GB RAM system, close unnecessary applications and avoid running database, API, MLflow, and training processes all at once.
