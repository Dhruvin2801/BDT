"""Phase 6 analytics on the SYNTHETIC 12-month history in BDT_Wooden_Decor_Inventory.xlsx.

All data is synthetic (seed 20261119) with planted patterns. Results describe the
simulation, not a real business. Run:  python analytics/phase6.py
Outputs: analytics/out/*.csv and printed tables.
"""
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
XL = ROOT / "data" / "BDT_Wooden_Decor_Inventory.xlsx"
OUT = ROOT / "analytics" / "out"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261119)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def boot_ci(x, w=None, reps=5000):
    x = np.asarray(x, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    idx = RNG.integers(0, len(x), (reps, len(x)))
    stats = (x[idx] * w[idx]).sum(1) / w[idx].sum(1)
    return np.percentile(stats, [2.5, 97.5])


def prop_row(name, k, n, note=""):
    lo, hi = wilson(k, n)
    return {"KPI": name, "k": k, "N": n, "value": k / n, "ci_low": lo, "ci_high": hi, "note": note}


sheets = pd.read_excel(XL, sheet_name=None)
so = sheets["Sales_Orders"].dropna(subset=["Order ID"])
po = sheets["Purchase_History"].dropna(subset=["PO ID"])
jobs = sheets["Job_History"].dropna(subset=["Work order"])
wd = sheets["Weekly_Demand"].dropna(subset=["Week start (Mon)"])
ws = sheets["Workstations"].dropna(subset=["Workstation"])
bom = sheets["BOM"].dropna(subset=["Finished SKU"])
sup = sheets["Supplier_Items"].dropna(subset=["Supplier ID"])

# ---------- 1. KPI baseline (AS-IS) ----------
rows = []
ontime = so["Dispatch date"] <= so["Promised date"]
otif = ontime & (so["Shipped in full?"] == "Yes")
rows.append(prop_row("On-time dispatch, all orders", int(ontime.sum()), len(so), "dispatch <= promised"))
rows.append(prop_row("OTIF, all orders", int(otif.sum()), len(so)))
c01 = so["Customer ID"] == "C01"
rows.append(prop_row("OTIF, distributor C01", int(otif[c01].sum()), int(c01.sum())))
short = so["Delay reason"] == "Material shortage"
rows.append(prop_row("Orders delayed by material shortage", int(short.sum()), len(so)))
fin = so["Delay reason"] == "Finishing capacity"
rows.append(prop_row("Orders delayed by finishing capacity", int(fin.sum()), len(so)))
festive = so["Order date"].dt.month.isin([9, 10, 11])
rows.append(prop_row("OTIF, festive orders (Sep-Nov)", int(otif[festive].sum()), int(festive.sum())))
rows.append(prop_row("OTIF, non-festive orders", int(otif[~festive].sum()), int((~festive).sum())))
for s in ["S01", "S02"]:
    m = po["Supplier ID"] == s
    late = po.loc[m, "Actual receipt date"] > po.loc[m, "Original promised date"]
    rows.append(prop_row(f"{s} POs late vs original promise", int(late.sum()), int(m.sum())))
tim = po["Category"] == "Timber"
acc, rej = po.loc[tim, "Accepted qty"].sum(), po.loc[tim, "Rejected qty"].sum()
rows.append(prop_row("Timber qty rejected at receipt", int(rej), int(acc + rej), "unit = boards/sheets; units not independent, CI optimistic"))
kpi = pd.DataFrame(rows)

# continuous KPIs
paid = so.dropna(subset=["Paid date", "Invoice date"])
dtp = (paid["Paid date"] - paid["Invoice date"]).dt.days
vw = np.average(dtp, weights=paid["Order value (Rs)"])
lo, hi = boot_ci(dtp, paid["Order value (Rs)"])
inv_lag = (so["Invoice date"] - so["Dispatch date"]).dt.days
cont = pd.DataFrame([
    {"KPI": "Debtor days, value-weighted", "N": len(paid), "value": vw, "ci_low": lo, "ci_high": hi, "note": "bootstrap 95% CI"},
    {"KPI": "Debtor days, simple mean", "N": len(paid), "value": dtp.mean(), "ci_low": np.nan, "ci_high": np.nan, "note": f"median {dtp.median():.0f}"},
    {"KPI": "Invoice minus dispatch (days), mean", "N": int(inv_lag.notna().sum()), "value": inv_lag.mean(), "ci_low": inv_lag.min(), "ci_high": inv_lag.max(), "note": "ci cols = min/max"},
])

# compare with the sheet's own KPI_Baseline
kb = sheets["KPI_Baseline"].set_index(sheets["KPI_Baseline"].columns[0]).iloc[:, 0]
checks = [
    ("OTIF, all orders", kb.get("On-time-in-full (OTIF), all customers")),
    ("OTIF, distributor C01", kb.get("OTIF, distributor C01")),
    ("Orders delayed by material shortage", kb.get("Orders delayed by material shortage")),
    ("Orders delayed by finishing capacity", kb.get("Orders delayed by finishing capacity")),
    ("OTIF, festive orders (Sep-Nov)", kb.get("Festive-quarter (Sep-Nov order dates) OTIF")),
    ("Timber qty rejected at receipt", kb.get("Timber rejected at receipt")),
]
kpi["sheet_value"] = kpi["KPI"].map(dict(checks))
kpi.to_csv(OUT / "kpi_baseline.csv", index=False)
cont.to_csv(OUT / "kpi_baseline_continuous.csv", index=False)

# ---------- 2. Bottleneck view ----------
weeks = jobs["Week start"].nunique()
g = jobs.groupby("Workstation").agg(ops=("Operation", "size"), planned_min=("Planned minutes", "sum"),
                                    actual_min=("Actual minutes", "sum"), mean_wait_h=("Wait before start (h)", "mean"),
                                    p90_wait_h=("Wait before start (h)", lambda s: s.quantile(0.9)))
cap = ws.set_index("Workstation")["Capacity (hours / week)"]
g["actual_vs_planned"] = g["actual_min"] / g["planned_min"]
g["capacity_h_per_wk"] = cap
g["utilisation"] = (g["actual_min"] / 60 / weeks) / g["capacity_h_per_wk"].replace(0, np.nan)
g = g.sort_values("utilisation", ascending=False)
g.to_csv(OUT / "bottleneck_by_workstation.csv")

# ---------- 3. TR-02 forecast ----------
y = wd.set_index("Week start (Mon)")["TR-02"].astype(float)
H = 12  # held-out final weeks, one-step-ahead rolling
test_idx = range(len(y) - H, len(y))
f_naive = [y.iloc[i - 1] for i in test_idx]
f_ma4 = [y.iloc[i - 4:i].mean() for i in test_idx]
actual = [y.iloc[i] for i in test_idx]
fc = pd.DataFrame({"week": y.index[len(y) - H:], "actual": actual, "naive_last_week": f_naive, "ma4": f_ma4})
fc["err_naive"] = (fc["actual"] - fc["naive_last_week"]).abs()
fc["err_ma4"] = (fc["actual"] - fc["ma4"]).abs()
fc.to_csv(OUT / "forecast_tr02_holdout.csv", index=False)
mae_n, mae_m = fc["err_naive"].mean(), fc["err_ma4"].mean()
ma4_wins = int((fc["err_ma4"] < fc["err_naive"]).sum())

# ---------- 4. Suggested reorder level for WD-01 boards ----------
per_unit = bom[bom["Component"] == "WD-01"].set_index("Finished SKU")["Qty per finished unit"]
boards_wk = sum(wd[s].astype(float) * q for s, q in per_unit.items())
lead_wd = float(sup[(sup["Supplier ID"] == "S01") & (sup["Item code"] == "WD-01")]["Lead time (working days)"].iloc[0])
L = lead_wd / 6  # weeks (6-day week)
recent = boards_wk.iloc[-12:]
mu, sd = recent.mean(), recent.std(ddof=1)
z = 1.65  # ~95% cycle service level (assumption)
rop = mu * L + z * sd * math.sqrt(L)

# ---------- print ----------
pd.set_option("display.width", 160)
print("SYNTHETIC DATA (seed 20261119). Planted patterns; not evidence about a real firm.\n")
print("1) KPI baseline, proportions with Wilson 95% CI")
print(kpi.round(3).to_string(index=False))
print("\n   Continuous KPIs")
print(cont.round(1).to_string(index=False))
print(f"\n2) Bottleneck view ({weeks} weeks of job records)")
print(g.round(2).to_string())
print(f"\n3) TR-02 forecast, last {H} weeks held out, one-step-ahead")
print(fc.round(1).to_string(index=False))
print(f"   MAE naive(last week) = {mae_n:.1f}   MAE 4-wk moving avg = {mae_m:.1f}   MA4 better in {ma4_wins}/{H} weeks")
print("   Seasonal naive (same week last year) NOT possible: only 52 weeks of history.")
print(f"\n4) WD-01 reorder level: last-12-wk board use mean {mu:.1f}/wk, sd {sd:.1f}; S01 lead {lead_wd:.0f} working days = {L:.2f} wk")
print(f"   ROP = mu*L + 1.65*sd*sqrt(L) = {rop:.1f} boards   (sheet's current reorder level: 40)")
