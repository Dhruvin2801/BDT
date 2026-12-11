"""Run the day before the class demo (takes ~5-10 min):
1. reset all demo transactions  2. recreate the two C01 invoices + lot passports (dues, MSMED, passports)
3. run the demo order up to production with job cards left OPEN (order, check, confirm, POs, supplier confirmations, receipts, work orders)
4. put demo artisan Mohan Lal (E05, used by /as artisan) on Cutting, the first ready step, so /kaam shows a job.
5. finish Cutting, Sanding and Assembly on the 30 key-holder (HK-01) order so its Finishing job is ready for the
   Power Apps artisan (Finishing: Ajay Gupta E08 / Raju Das E09). The 50-tray order stays at Cutting for Telegram.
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
import test_spine  # loads the fresh demo_state.json written by the run above
test_spine.job_cards_complete(test_spine.ST["wo"]["HK-01"], 30, upto_seq=3)
print("\nREADY: Telegram demo -> Mohan Lal (/as artisan) sees the 50-tray Cutting job.")
print("       Power Apps demo -> Finishing artisan (E08/E09) sees the 30 key-holder 'Stain and finish' job.")
