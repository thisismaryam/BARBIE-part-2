"""python -m friday starts FRIDAY, greets you and stops on quit (TODOs 1 and 2).

    python -m pytest
"""
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).parent.parent  # the folder above friday/, where python -m friday is typed


def test_python_m_friday_greets_and_quits():
    try:
        run = subprocess.run([sys.executable, "-m", "friday"], cwd=HOME, input="Sam\nquit\n",
                             capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        raise AssertionError("TODO 2 in friday/main.py: FRIDAY didn't stop when it was sent quit.") from None
    assert run.returncode == 0, f"python -m friday stopped with an error. The last lines it printed:\n{run.stderr[-600:]}"
    assert "Sam" in run.stdout, (
        "TODO 1 in friday/__main__.py and TODO 2 in friday/main.py: python -m friday should ask your name and greet you, "
        f"but it printed {run.stdout.strip()[:200]!r}.")
