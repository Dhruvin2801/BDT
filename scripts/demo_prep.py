"""Run the day before the class demo (takes ~5-10 min):
1. reset all demo transactions  2. recreate the two C01 invoices + lot passports (dues, MSMED, passports)
3. run the demo order up to production with job cards left OPEN (order, check, confirm, POs, supplier confirmations, receipts, work orders)
4. put demo artisan Mohan Lal (E05, used by /as artisan) on Cutting, the first ready step, so /kaam shows a job.
Usage: python scripts/demo_prep.py
"""
import os, subprocess, sys, pathlib
S = pathlib.Path(__file__).resolve().parent
run = lambda *a, **env: subprocess.run([sys.executable, *a], cwd=S, check=True, env={**os.environ, "PYTHONIOENCODING": "utf-8", **env})
run("reset_demo.py")
run("demo_money.py")
run("test_spine.py", *[f"step{i}" for i in range(1, 8)], OPEN_JOBS="1")
sys.path.insert(0, str(S)); from erp import update
update("Employee", "HR-EMP-00005", {"shivalik_workstation": "Cutting"})
print("\nREADY: order in production with open job cards; Mohan Lal (/as artisan) is on Cutting.")
