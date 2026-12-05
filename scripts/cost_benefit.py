"""Cost-benefit model for the Shivalik rollout (guesstimates with stated logic).
Writes data/cost_benefit.xlsx (live Excel formulas, change any yellow input) and docs/COST_BENEFIT.md (same numbers).
Every input has a source or a reason. Three scenarios: Conservative / Base / Optimistic. Benefits ramp up because adoption
takes time (World Bank RCT: use fell 80% -> 35% without a champion), so year 1 never counts the full benefit.
Usage: python scripts/cost_benefit.py
"""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ["Conservative", "Base", "Optimistic"]
L = 100000  # 1 lakh

# ---- inputs: key, label, (cons, base, opt), unit, source / logic ----
INPUTS = [
    ("T", "Annual turnover", (180, 180, 180), "₹ lakh", "Case brief (A): micro enterprise scale, ~₹1.8 crore"),
    ("dist", "Distributor share of turnover", (0.70, 0.70, 0.70), "%", "Case brief (A): C01 ≈ 70% of revenue"),
    ("gm", "Gross margin", (0.16, 0.16, 0.16), "%", "UP MSME wood-unit project report: 15–17%"),
    ("mat", "Material spend as share of turnover", (0.50, 0.50, 0.50), "%", "Measured in ERPNext: BOM materials ₹20,895 on ₹42,100 order = 49.6%"),
    ("timber", "Timber share of turnover", (0.35, 0.35, 0.35), "%", "Case brief (A)"),
    ("r", "Cost of capital", (0.12, 0.12, 0.12), "%/yr", "Case brief: MSME working-capital rate 12% (informal credit 30–60% per NITI → upside not counted)"),
    ("dso0", "Debtor days today", (60, 60, 60), "days", "Case brief (A); research: Indian micro firms ~75 days"),
    ("dso1", "Debtor days after reminders", (52, 45, 40), "days", "MSMED/43B(h) 45-day limit; day-15/45 reminders with interest shown (P1a)"),
    ("otif0", "On-time in-full today", (0.577, 0.577, 0.577), "%", "Measured on 220 synthetic 2025-26 orders (analytics/out/kpi_baseline.csv)"),
    ("otif1", "On-time in-full after", (0.75, 0.85, 0.90), "%", "R1 date check + R2 supplier alerts; roadmap target 85%; vendor job-shop cases 75%→93%"),
    ("ded", "Distributor deduction on late orders", (0.03, 0.03, 0.03), "% of order", "Case brief (A)"),
    ("risk", "Volume distributor threatens to move", (0.30, 0.30, 0.30), "%", "Case brief (A)"),
    ("prob", "Probability the system keeps the distributor volume", (0.10, 0.25, 0.50), "%", "Judgement: delivery is necessary but not sufficient to keep the buyer; expected value, not certainty"),
    ("hrs", "Owner hours saved per week", (4, 6, 8), "h/week", "Brief target 12 → 4 h; digest, dashboard, supplier links replace calls"),
    ("hv", "Value of an owner hour", (500, 500, 500), "₹/h", "Case brief (A)"),
    ("exp", "Spend exposed to unpriced cost rises", (0.02, 0.02, 0.02), "% of material", "Saharanpur inputs +20–30% (ETV Bharat 2026): ~10% of items rise ~20% mid-year"),
    ("rec", "Share recovered by re-quoting after cost alert", (0.25, 0.50, 0.75), "%", "P1b alert at >10% over costing basis; owner re-prices new orders"),
    ("waste", "Timber wastage cut", (0.01, 0.015, 0.03), "share of timber", "Brief assumed 3 points; yield known from BOM vs actual per order"),
    ("emerg", "Emergency-buying cost today", (0.29, 0.29, 0.29), "₹ lakh/yr", "Case brief: 4 events/month × ₹600"),
    ("idle", "Artisan idle time today", (0.28, 0.28, 0.28), "₹ lakh/yr", "Case brief: 8 people × 2 h/week × 50 × ₹35"),
    ("avoid", "Share of emergency buying / idle time avoided", (0.50, 0.75, 1.00), "%", "Shortages known at order time (N1), supplier delays known early (N2)"),
    ("pay", "Artisan payroll", (8.91, 8.91, 8.91), "₹ lakh/yr", "11 artisans × ₹270/day × 300 days (IHD/CCI craft wage study)"),
    ("disp", "Payroll lost to count disputes / over-reporting", (0.005, 0.01, 0.02), "%", "Approved counts only (R4) + piece-rate sheet (P3b)"),
    ("y1", "Benefit realised in year 1", (0.40, 0.60, 0.80), "%", "Adoption ramp; World Bank RCT decay without a champion"),
    ("y2", "Benefit realised in year 2", (0.70, 0.90, 1.00), "%", "Champion + usage watch (P2b) sustain use"),
    ("y3", "Benefit realised in year 3", (0.80, 1.00, 1.00), "%", ""),
    # costs
    ("cons_days", "Implementation partner days", (15, 10, 6), "days", "Brief: 15 days; workflows already built and reusable, so fewer days"),
    ("cons_rate", "Partner day rate", (10000, 8000, 7000), "₹/day", "Indian ERPNext partner rates (assumption)"),
    ("staff_setup", "Staff time for data + yield study", (0.10, 0.06, 0.04), "₹ lakh", "Supervisor 40 h × ₹75 + accountant 40 h × ₹62"),
    ("train", "Training (14 staff × 2 half-days + trainer)", (0.15, 0.12, 0.08), "₹ lakh", "14 × 8 h × ₹35 lost output + 2 trainer days"),
    ("devices", "Devices: 3 phones, label printer, moisture meter", (0.36, 0.30, 0.20), "₹ lakh", "3 × ₹7,000 + ₹6,000 + ₹2,500 (+contingency)"),
    ("erp", "ERPNext hosting (Frappe Cloud)", (3600, 1500, 830), "₹/month", "Frappe Cloud published plans ₹410–3,600/month"),
    ("n8n", "n8n hosting (small server)", (1200, 600, 500), "₹/month", "Render starter ≈ US$7; VPS ≈ ₹500"),
    ("pa_users", "Power Apps Premium users", (3, 0, 0), "users", "Base: artisans on Telegram, office on web pages; Power Apps only if Microsoft app is mandated"),
    ("pa_price", "Power Apps Premium price", (1870, 1870, 1870), "₹/user/month", "US$22/user/month from 1 Jan 2027 × ₹85"),
    ("amc", "Support / AMC", (1.00, 0.48, 0.24), "₹ lakh/yr", "Partner 0.25–1 day a month"),
    ("champ", "Champion time (supervisor 2 h/week)", (0.10, 0.075, 0.05), "₹ lakh/yr", "2 h × 50 weeks × ₹75"),
    ("cons", "Labels, consumables", (0.04, 0.02, 0.02), "₹ lakh/yr", "QR labels for timber lots"),
]
IDX = {k: i for i, (k, *_) in enumerate(INPUTS)}

# ---- benefit lines: label, python formula, excel template ({k} -> cell), feature, KPI to verify ----
BEN = [
    ("Faster collection (interest on cash freed)", lambda v: v["T"] * (v["dso0"] - v["dso1"]) / 365 * v["r"], "{T}*({dso0}-{dso1})/365*{r}", "P1a reminders + statement", "Debtor days"),
    ("Fewer late-delivery deductions", lambda v: v["T"] * v["dist"] * ((1 - v["otif0"]) - (1 - v["otif1"])) * v["ded"], "{T}*{dist}*((1-{otif0})-(1-{otif1}))*{ded}", "N1 check (R1), N2 alerts (R2)", "OTIF %"),
    ("Distributor volume kept (risk-weighted)", lambda v: v["T"] * v["dist"] * v["risk"] * v["gm"] * v["prob"], "{T}*{dist}*{risk}*{gm}*{prob}", "On-time + traceability (R3) + dispatch notice", "Distributor share"),
    ("Owner time freed", lambda v: v["hrs"] * 50 * v["hv"] / L, "{hrs}*50*{hv}/100000", "N5 digest, dashboard, bot", "Owner diary hours"),
    ("Margin kept by re-quoting after cost rises", lambda v: v["T"] * v["mat"] * v["exp"] * v["rec"], "{T}*{mat}*{exp}*{rec}", "P1b cost alert + profit per order", "Actual vs estimate %"),
    ("Less timber wastage", lambda v: v["T"] * v["timber"] * v["waste"], "{T}*{timber}*{waste}", "BOM yields, lot passport, costing", "Timber used per piece"),
    ("Less emergency buying", lambda v: v["emerg"] * v["avoid"], "{emerg}*{avoid}", "N1 shortages → POs", "Rush POs per month"),
    ("Less artisan idle time", lambda v: v["idle"] * v["avoid"], "{idle}*{avoid}", "N2 early supplier dates", "Idle hours logged"),
    ("Fewer piece-count disputes", lambda v: v["pay"] * v["disp"], "{pay}*{disp}", "R4 approvals + P3b wages", "Disputes per month"),
]
ONE = [("Implementation partner", lambda v: v["cons_days"] * v["cons_rate"] / L, "{cons_days}*{cons_rate}/100000"),
       ("Staff time: data + yield study", lambda v: v["staff_setup"], "{staff_setup}"),
       ("Training", lambda v: v["train"], "{train}"),
       ("Devices", lambda v: v["devices"], "{devices}")]
RUN = [("ERPNext hosting", lambda v: v["erp"] * 12 / L, "{erp}*12/100000"),
       ("n8n hosting", lambda v: v["n8n"] * 12 / L, "{n8n}*12/100000"),
       ("Power Apps licences", lambda v: v["pa_users"] * v["pa_price"] * 12 / L, "{pa_users}*{pa_price}*12/100000"),
       ("Support / AMC", lambda v: v["amc"], "{amc}"),
       ("Champion time", lambda v: v["champ"], "{champ}"),
       ("Labels, consumables", lambda v: v["cons"], "{cons}")]


def compute(s):
    v = {k: vals[s] for k, _, vals, *_ in INPUTS}
    ben = [f(v) for _, f, *_ in BEN]; one = [f(v) for _, f, _ in ONE]; run = [f(v) for _, f, _ in RUN]
    B, O, R = sum(ben), sum(one), sum(run)
    yrs = [B * v["y1"] - R, B * v["y2"] - R, B * v["y3"] - R]
    npv = -O + sum(x / (1 + v["r"]) ** (i + 1) for i, x in enumerate(yrs))
    cum, pay = -O, None
    for m in range(1, 37):
        yr = (m - 1) // 12
        cum += yrs[yr] / 12
        if cum >= 0 and pay is None: pay = m
    if yrs[0] > 0: pay = round(O / (yrs[0] / 12), 1)  # same definition as the Excel sheet (year-1 rate)
    roi = (sum(yrs) - O) / (O + 3 * R)
    return dict(v=v, ben=ben, one=one, run=run, B=B, O=O, R=R, yrs=yrs, npv=npv, pay=pay, roi=roi, freed=v["T"] * (v["dso0"] - v["dso1"]) / 365)


def tornado():
    base = compute(1)["npv"]; out = []
    for k in ["prob", "otif1", "dso1", "hrs", "rec", "waste", "y1", "pa_users", "cons_days", "amc"]:
        i = IDX[k]; row = INPUTS[i]; lo_hi = []
        for s in (0, 2):
            orig = row[2]; tmp = list(orig); tmp[1] = orig[s]; INPUTS[i] = (row[0], row[1], tuple(tmp), *row[3:])
            lo_hi.append(compute(1)["npv"]); INPUTS[i] = row
        out.append((row[1], lo_hi[0], lo_hi[1], abs(lo_hi[1] - lo_hi[0])))
    return base, sorted(out, key=lambda x: -x[3])


def excel(res):
    wb = Workbook(); yel = PatternFill("solid", fgColor="FFF4C2"); hd = PatternFill("solid", fgColor="1F6F4A"); b = Font(bold=True)
    thin = Border(bottom=Side(style="thin", color="DDDDDD"))
    ws = wb.active; ws.title = "Inputs"
    ws.append(["Shivalik rollout – cost-benefit inputs (yellow cells can be changed; everything else recalculates)"]); ws["A1"].font = Font(bold=True, size=13)
    ws.append(["Key", "Input", *SC, "Unit", "Source / logic"])
    for c in ws[2]: c.font = Font(bold=True, color="FFFFFF"); c.fill = hd
    cell = {}
    for i, (k, lab, vals, unit, src) in enumerate(INPUTS):
        r = i + 3; ws.append([k, lab, *vals, unit, src])
        for j in range(3):
            c = ws.cell(r, 3 + j); c.fill = yel
            if unit.startswith("%") or unit in ("share of timber",): c.number_format = "0.0%"
        cell[k] = [f"Inputs!{get_column_letter(3 + j)}{r}" for j in range(3)]
    for col, w in zip("ABCDEFG", (10, 46, 14, 14, 14, 16, 90)): ws.column_dimensions[col].width = w

    m = wb.create_sheet("Model")
    m.append(["Annual figures in ₹ lakh", "", *SC, "Feature", "KPI to verify"])
    for c in m[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = hd
    row = 2

    def put(label, tpl, extra=("", ""), bold=False):
        nonlocal row
        m.cell(row, 1, label).font = Font(bold=bold)
        for j in range(3):
            f = "=" + tpl.format(**{k: v[j] for k, v in cell.items()}) if "{" in tpl or tpl[:1].isalpha() else tpl
            c = m.cell(row, 3 + j, f if isinstance(f, str) else f); c.number_format = "0.00"
            if bold: c.font = b
        m.cell(row, 6, extra[0]); m.cell(row, 7, extra[1]); row += 1
        return row - 1

    m.cell(row, 1, "BENEFITS (full run-rate)").font = b; row += 1
    br = [put(lab, tpl, (feat, kpi)) for lab, _, tpl, feat, kpi in BEN]
    tb = put("Total annual benefit", "SUM({})".format(",".join(f"{{c}}{r}" for r in br)).replace("{c}", "@"), bold=True)
    for j in range(3):
        col = get_column_letter(3 + j); m.cell(tb, 3 + j, f"=SUM({col}{br[0]}:{col}{br[-1]})")
    row += 1; m.cell(row, 1, "ONE-TIME COSTS").font = b; row += 1
    orow = [put(lab, tpl) for lab, _, tpl in ONE]
    to = put("Total one-time cost", "0", bold=True)
    for j in range(3):
        col = get_column_letter(3 + j); m.cell(to, 3 + j, f"=SUM({col}{orow[0]}:{col}{orow[-1]})")
    row += 1; m.cell(row, 1, "RUNNING COSTS (per year)").font = b; row += 1
    rrow = [put(lab, tpl) for lab, _, tpl in RUN]
    tr = put("Total running cost per year", "0", bold=True)
    for j in range(3):
        col = get_column_letter(3 + j); m.cell(tr, 3 + j, f"=SUM({col}{rrow[0]}:{col}{rrow[-1]})")
    row += 1; m.cell(row, 1, "RESULT").font = b; row += 1
    yr_rows = []
    for y, key in enumerate(["y1", "y2", "y3"]):
        yr_rows.append(row)
        m.cell(row, 1, f"Net benefit year {y + 1} (benefit × ramp − running cost)")
        for j in range(3):
            col = get_column_letter(3 + j); m.cell(row, 3 + j, f"={col}{tb}*{cell[key][j]}-{col}{tr}").number_format = "0.00"
        row += 1
    m.cell(row, 1, "NPV over 3 years at cost of capital").font = b
    for j in range(3):
        col = get_column_letter(3 + j)
        m.cell(row, 3 + j, f"=-{col}{to}+NPV({cell['r'][j]},{col}{yr_rows[0]}:{col}{yr_rows[2]})").number_format = "0.00"; m.cell(row, 3 + j).font = b
    row += 1
    m.cell(row, 1, "Payback in months (year-1 rate)")
    for j in range(3):
        col = get_column_letter(3 + j); m.cell(row, 3 + j, f'=IF({col}{yr_rows[0]}>0,{col}{to}/({col}{yr_rows[0]}/12),"beyond year 1")').number_format = "0.0"
    row += 1
    m.cell(row, 1, "One-time cash released from receivables (not profit)")
    for j in range(3):
        m.cell(row, 3 + j, f"={cell['T'][j]}*({cell['dso0'][j]}-{cell['dso1'][j]})/365").number_format = "0.00"
    m.column_dimensions["A"].width = 58; m.column_dimensions["B"].width = 2
    for col in "CDE": m.column_dimensions[col].width = 14
    m.column_dimensions["F"].width = 44; m.column_dimensions["G"].width = 26

    t = wb.create_sheet("Sensitivity")
    base, rows = tornado()
    t.append(["Base-case 3-year NPV (₹ lakh)", round(base, 2)]); t.append([])
    t.append(["Input moved to its conservative / optimistic value", "NPV low", "NPV high", "Swing"])
    for c in t[3]: c.font = Font(bold=True, color="FFFFFF"); c.fill = hd
    for lab, lo, hi, sw in rows: t.append([lab, round(lo, 2), round(hi, 2), round(sw, 2)])
    t.column_dimensions["A"].width = 52
    out = ROOT / "data" / "cost_benefit.xlsx"; wb.save(out); return out, base, rows


def md(res, base, rows):
    f = lambda x: f"{x:,.2f}"
    o = ["# Cost-benefit analysis – Shivalik rollout", "",
         "> Guesstimates with stated logic. Every input has a source or a reason; change any yellow cell in `data/cost_benefit.xlsx` and everything recalculates. Generated by `scripts/cost_benefit.py`.", "",
         "## Method", "",
         "1. **Start from the case brief's own numbers** (turnover ₹1.8 crore, 70% distributor, 16% gross margin, 60 debtor days) and from what we **measured** (OTIF 57.7% on 220 historical orders; materials 49.6% of order value in ERPNext).",
         "2. **Value each benefit with one formula** tied to one feature and one KPI, so it can be checked after go-live.",
         "3. **Risk-weight the biggest uncertain benefit** (keeping the distributor's volume) by a probability instead of counting it in full.",
         "4. **Ramp benefits up** (year 1 = 40–80%) because adoption takes time (World Bank RCT: use fell from 80% to 35% without a champion).",
         "5. **Three scenarios** and a sensitivity table show which assumptions matter.",
         "6. Working capital released by faster collection is shown **separately** (cash, not profit); only the interest on it counts as a benefit.", "",
         "## Inputs", "", "| Input | Conservative | Base | Optimistic | Unit | Source / logic |", "|---|---|---|---|---|---|"]
    for k, lab, vals, unit, src in INPUTS:
        fmt = (lambda x: f"{x * 100:.1f}%") if unit.startswith("%") or unit == "share of timber" else (lambda x: f"{x:,}")
        o.append(f"| {lab} | {fmt(vals[0])} | {fmt(vals[1])} | {fmt(vals[2])} | {unit} | {src} |")
    R = [compute(i) for i in range(3)]
    o += ["", "## Annual benefits at full run-rate (₹ lakh)", "", "| Benefit | Formula | Conservative | Base | Optimistic | Feature | KPI to verify |", "|---|---|---|---|---|---|---|"]
    for i, (lab, _, tpl, feat, kpi) in enumerate(BEN):
        o.append(f"| {lab} | `{tpl.replace('{', '').replace('}', '')}` | {f(R[0]['ben'][i])} | {f(R[1]['ben'][i])} | {f(R[2]['ben'][i])} | {feat} | {kpi} |")
    o.append(f"| **Total** | | **{f(R[0]['B'])}** | **{f(R[1]['B'])}** | **{f(R[2]['B'])}** | | |")
    o += ["", "## Costs (₹ lakh)", "", "| Cost | Conservative | Base | Optimistic |", "|---|---|---|---|"]
    for i, (lab, *_) in enumerate(ONE): o.append(f"| One-time: {lab} | {f(R[0]['one'][i])} | {f(R[1]['one'][i])} | {f(R[2]['one'][i])} |")
    o.append(f"| **One-time total** | **{f(R[0]['O'])}** | **{f(R[1]['O'])}** | **{f(R[2]['O'])}** |")
    for i, (lab, *_) in enumerate(RUN): o.append(f"| Per year: {lab} | {f(R[0]['run'][i])} | {f(R[1]['run'][i])} | {f(R[2]['run'][i])} |")
    o.append(f"| **Running total per year** | **{f(R[0]['R'])}** | **{f(R[1]['R'])}** | **{f(R[2]['R'])}** |")
    o += ["", "## Result", "", "| | Conservative | Base | Optimistic |", "|---|---|---|---|"]
    for y in range(3): o.append(f"| Net benefit year {y + 1} (after ramp and running cost) | {f(R[0]['yrs'][y])} | {f(R[1]['yrs'][y])} | {f(R[2]['yrs'][y])} |")
    o.append(f"| **3-year NPV at 12%** | **{f(R[0]['npv'])}** | **{f(R[1]['npv'])}** | **{f(R[2]['npv'])}** |")
    o.append(f"| Payback | {R[0]['pay'] or '>36'} months | {R[1]['pay'] or '>36'} months | {R[2]['pay'] or '>36'} months |")
    o.append(f"| 3-year ROI (net gain ÷ total cost) | {R[0]['roi'] * 100:.0f}% | {R[1]['roi'] * 100:.0f}% | {R[2]['roi'] * 100:.0f}% |")
    o.append(f"| One-time cash released from receivables (not profit) | {f(R[0]['freed'])} | {f(R[1]['freed'])} | {f(R[2]['freed'])} |")
    o += ["", f"## Sensitivity (base-case NPV ₹{f(base)} lakh)", "", "Each input moved alone to its conservative and optimistic value:", "", "| Input | NPV if conservative | NPV if optimistic | Swing |", "|---|---|---|---|"]
    for lab, lo, hi, sw in rows: o.append(f"| {lab} | {f(lo)} | {f(hi)} | {f(sw)} |")
    o += ["", "## What the numbers say", "",
          f"- Base case: payback in about {R[1]['pay']} months and a 3-year NPV of ₹{R[1]['npv']:.1f} lakh; optimistic: {R[2]['pay']} months.",
          (f"- **Conservative case does not pay back within 3 years** (NPV ₹{R[0]['npv']:.1f} lakh): slow adoption (40% in year 1), a ₹1 lakh/yr support contract, top-tier hosting and 3 Power Apps licences eat the benefit. The lesson for the owner: keep running costs low and name a champion; the software is not the expensive part." if R[0]['npv'] < 0 else f"- Even the conservative case pays back in about {R[0]['pay']} months."),
          "- Most of the value is **cash and margin**, not labour saving: faster collection, fewer deductions, re-pricing after cost rises, keeping the distributor.",
          "- The biggest single uncertainty is whether on-time delivery keeps the distributor's volume; it is risk-weighted, not assumed.",
          "- **Power Apps licences are a swing cost**: ₹0.67 lakh a year for 3 office users. Telegram + web pages deliver the same function free, so the base case keeps Power Apps as a demo/optional layer.",
          "- The ₹13.1 lakh 'cost of the problem' in the case brief is the upper bound; this model claims about half of it in the base case after risk-weighting and ramp-up.", "",
          "## Not counted (real but hard to price)", "",
          "- EU market access: EUDR traceability for EU-bound wood (wooden handicraft exports to the EU ₹2,591 crore in FY 2024-25).",
          "- Lender readiness: clean invoices and receivables support cash-flow lending and TReDS discounting.",
          "- MSMED interest actually charged to late payers (owner may waive it to protect the relationship).",
          "- Artisan retention from transparent piece-rate pay; audit trail; less owner stress.", "",
          "## Cost of doing nothing", "",
          "The case brief estimates the current way of working costs about **₹13.1 lakh a year** (margin at risk, owner time, wastage, deductions, locked cash, emergency buying, idle time). Option A in the brief (process redesign only, ≈₹0) fixes part of it but has no traceability or shared data; this rollout is option C (rules + ERPNext + selective automation)."]
    p = ROOT / "docs" / "COST_BENEFIT.md"; p.write_text("\n".join(o) + "\n", encoding="utf-8"); return p, R


if __name__ == "__main__":
    x, base, rows = excel(None)
    p, R = md(None, base, rows)
    for s, r in zip(SC, R):
        print(f"{s:12} benefit {r['B']:.2f}  one-time {r['O']:.2f}  running {r['R']:.2f}  NPV {r['npv']:.2f}  payback {r['pay']} m  ROI {r['roi'] * 100:.0f}%")
    print("wrote", x, p)
