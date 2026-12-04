# Python interpreter map (Windows PC)

Date: 2026-12-03. Read-only survey; nothing installed or changed.

## Resolution

| Command | Git Bash | PowerShell |
|---|---|---|
| `python` | `D:/m4bwa/Claude/Projects/Ai/voxmel-lab/.venv/Scripts/python` (a venv dir is on PATH first) | same (`Get-Command`, `where.exe`) |
| `py` | `C:/WINDOWS/py.exe`; default (`*`) is the voxmel-lab venv | same |
| `python3` | WindowsApps Store stub (not a real Python: prints "Python was not found") | same |
| `uv` | `D:/Tools/uv/uv.exe`, uv 0.12.10 (2026-09-04) | same |
| `conda` | absent | absent |

Fallbacks behind `python` on PATH: `C:/Program Files/Python314`, then `.../Programs/Python/Python311`, then the Store stub.

Default `sys.stdout.encoding`: **cp1252** in Git Bash (pipe), **utf-8** in PowerShell. `PYTHONUTF8` is not set (process or User env).

## Interpreters

Modules checked: PIL, numpy, torch, youtube_transcript_api, requests, yaml, pytest, ruff. `youtube_transcript_api` is on none of them. Torch checked from a clean cwd: a stray `torch/` folder in `AppData/Local/Temp` makes `find_spec` report a false namespace hit when run from there.

| Interpreter | Version | Invoke | Modules |
|---|---|---|---|
| `D:/m4bwa/Claude/Projects/Ai/voxmel-lab/.venv/Scripts/python.exe` (venv, base Python311) | 3.11.9 | `python`, `py` | PIL, numpy, torch, requests, yaml |
| `C:/Program Files/Python314/python.exe` | 3.14.6 | `py -3.14` | PIL, numpy, requests, yaml, pytest, ruff |
| `C:/Users/m4bwa/AppData/Local/Programs/Python/Python311/python.exe` | 3.11.9 | `py -3.11` | numpy |
| `D:/Tools/uv/python/cpython-3.14.7-windows-x86_64-none/python.exe` | 3.14.7 | `py -V:Astral/CPython3.14.7`, `uv run -p 3.14` | PIL, numpy, requests, yaml, pytest, ruff |
| `D:/Tools/uv/python/cpython-3.13-windows-x86_64-none/python.exe` | 3.13.15 | `uv run -p 3.13` | none |
| `D:/Tools/uv/python/cpython-3.12.14-windows-x86_64-none/python.exe` | 3.12.14 | `py -V:Astral/CPython3.12.14`, `uv run -p 3.12` | none |
| `D:/Tools/uv/python/cpython-3.11-windows-x86_64-none/python.exe` | 3.11.13 | `uv run -p 3.11` | numpy |
| `D:/Tools/uv/python/cpython-3.10.15-windows-x86_64-none/python.exe` (also 3.10.21) | 3.10.15 | `uv run -p 3.10` | none |
| `D:/Tools/uv/python/cpython-3.9.25-windows-x86_64-none/python.exe` | 3.9.25 | `py -V:Astral/CPython3.9.25`, `uv run -p 3.9` | none |
| `D:/ComfyUI/.venv/Scripts/python.exe` (venv, base Python314) | 3.14.6 | full path | PIL, numpy, torch, requests, yaml |
| `D:/m4bwa/Claude/Projects/Ai/photowright-lab/lineart-venv/Scripts/python.exe` (venv, base Python311) | 3.11.9 | full path | numpy |
| `D:/m4bwa/Claude/Projects/VoiceAgent/.venv/Scripts/python.exe` (venv, base Python311) | 3.11.9 | full path | PIL, numpy, torch, requests, yaml |
| `D:/m4bwa/Claude/Projects/VoiceAgent/.venv_uv/Scripts/python.exe` | broken | - | base `AppData/Roaming/uv/python/cpython-3.11.16` is gone |
| `C:/Users/m4bwa/AppData/Local/Microsoft/WindowsApps/python.exe`, `python3.exe` | stub | - | not a Python |

No `python_embeded` under D:/ComfyUI or D:/m4bwa/Claude/Projects (depth 4); ComfyUI uses `.venv`.

## Which interpreter for what

- **General scripts, tests, lint**: `py -3.14` (Program Files 3.14.6): has pytest, ruff, PIL, numpy, requests, yaml. Do not rely on bare `python`: it is the voxmel-lab venv, only because that venv's Scripts dir sits first on PATH.
- **Torch / GPU work**: `D:/ComfyUI/.venv/Scripts/python.exe` (3.14, torch) for ComfyUI; voxmel-lab or VoiceAgent venvs (3.11, torch) for their own projects. No system interpreter has torch.
- **Reproducible per-project envs**: `uv` with the managed Pythons under `D:/Tools/uv/python` (3.9 to 3.14).
- **Never** use `python3` (Store stub) or `VoiceAgent/.venv_uv` (dead base).
- **youtube_transcript_api**: installed nowhere; needs a uv venv or `uv run --with youtube-transcript-api`.
- **Unicode output from Git Bash**: stdout defaults to cp1252; set `PYTHONUTF8=1` or `PYTHONIOENCODING=utf-8`, or call `sys.stdout.reconfigure(encoding="utf-8")`.
