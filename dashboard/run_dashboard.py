
import subprocess
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
app_file = project_root / "dashboard" / "app.py"

subprocess.run(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_file)
    ],
    cwd=project_root,
    check=True
)
