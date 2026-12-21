"""Runs the whole project pipeline in order:  python src/run_all.py"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
STEPS = ["01_preprocess.py", "02_eda.py", "03_visualisations.py", "04_build_dashboard.py",
         "05_screenshots.py", "06_test_dashboard.py", "07_build_report.py",
         "08_build_final_report.py"]
for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    r = subprocess.run([sys.executable, str(SRC / step)], cwd=SRC.parent, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    print("\n".join(r.stdout.strip().splitlines()[-4:]))
    if r.returncode != 0:
        print(r.stderr[-2000:])
        sys.exit(f"{step} failed")
print("\nAll steps finished.")
