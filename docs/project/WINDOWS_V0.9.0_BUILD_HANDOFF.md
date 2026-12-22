# Windows v0.9.0 engine build

Use a clean checkout of the release revision and 64-bit Python 3.12 on Windows.
Run the following commands from the repository root in PowerShell, stopping if
any command fails. Install the hash-pinned CPU wheel first so the general
requirements keep the intended PyTorch build.

```powershell
py -3.12 -m venv .venv-packaging
.\.venv-packaging\Scripts\python.exe -m pip install --upgrade "pip==26.1.2" "setuptools<82" wheel
.\.venv-packaging\Scripts\python.exe -m pip install --no-cache-dir -r packaging\engine\requirements-windows-cpu.txt
.\.venv-packaging\Scripts\python.exe -m pip install -r requirements-packaged.txt
.\.venv-packaging\Scripts\python.exe -m pip check
.\.venv-packaging\Scripts\python.exe -c "import torch; print(torch.__version__, torch.version.cuda)"
```

Expect `2.13.0 None` or `2.13.0+cpu None`. Stop on any other result.
With the default packaging environment, run
`.\scripts\release\build-engine-windows.ps1`. The script checks the Python
architecture and PyTorch build before freezing the engine, then validates
the resulting bundle. Use the [release runbook](DESKTOP_UPDATE_RELEASE_RUNBOOK.md)
for the remaining release checks.
