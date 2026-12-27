"""Finds a C compiler: the program that turns C code into a program that runs."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENV = HERE / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def works(command):
    try:
        return subprocess.run(command + ["--version"], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def find():
    """The command of the first compiler that answers, or None."""
    for python in (str(VENV_PYTHON), sys.executable):
        if Path(python).exists() and works([python, "-m", "ziglang", "cc"]):
            return [python, "-m", "ziglang", "cc"]
    for name in ("gcc", "clang", "cc"):
        if shutil.which(name) and works([name]):
            return [name]
    return None


def install():
    """Puts the free compiler Zig into the folder .venv, and changes nothing else on the computer."""
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    subprocess.run([str(VENV_PYTHON), "-m", "pip", "install", "--quiet", "ziglang"], check=True)
