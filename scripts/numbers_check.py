"""Every number in the Shivalik report and deck, recomputed in one place. No libraries needed.
Run:  python scripts/numbers_check.py
Change any input in the INPUTS block and run again: every result below updates.
Labels: (S) = scenario assumption we set, (R) = from published research, (M) = from our simulated 220-order history,
        (L) = measured live on our ERPNext + n8n system, (E) = our estimate.
"""

# ---------------- INPUTS (base case) ----------------
T = 180            # turnover, Rs lakh a year                               (S) a typical micro wood unit
DIST = 0.70        # share of sales to distributor C01                       (S)
GM = 0.16          # gross margin                                            (R) UP MSME wood-unit report: 15-17%
TIMBER = 0.35      # timber as share of turnover                             (S)
MAT = 0.50         # all materials as share of turnover                      (L) Rs 20,895 of a Rs 42,100 order = 49.6%
R = 0.12           # cost of capital                                         (S) usual MSME working-capital rate
DSO0, DSO1 = 60, 45     # debtor days today -> after                         (S) -> (R) MSMED Act 45-day limit
OTIF0, OTIF1 = 0.577, 0.85  # on time in full today -> target                (M) 127/220 -> (E) target
DED = 0.03         # distributor deducts 3% on late orders                   (S)
AT_RISK = 0.30     # share of distributor volume threatened                  (S)
P_KEEP = 0.25      # chance our system is what keeps that volume              (E) we count only a quarter
OWNER_H = 6        # owner hours saved a week (12 -> 6)                       (E)
OWNER_RATE = 500   # value of an owner hour, Rs                              (S)
WASTE = 0.015      # timber waste cut                                        (E) half of the 3 points first assumed
COST_RISE = 0.02   # spend exposed to cost rises                             (R) Saharanpur inputs +20-30% (ETV Bharat)
REQUOTE = 0.50     # share recovered by re-quoting                           (E)
EMERG = 4 * 600 * 12 / 1e5   # emergency buys: 4 a month x Rs 600 x 12   (S)  = 0.29 lakh
IDLE = 8 * 2 * 50 * 35 / 1e5 # idle artisans: 8 x 2 h/wk x 50 wk x Rs 35/h (S)+(R) = 0.28 lakh
AVOID = 0.75       # share of emergency buys and idle time avoided           (E)
WAGE_DAY = 270     # artisan wage Rs/day                                     (R) IHD & Crafts Council of India
PAYROLL = 11 * WAGE_DAY * 300 / 1e5  # 11 artisans x 300 days               = 8.91 lakh
DISPUTE = 0.01     # payroll lost to count disputes                          (E)
ONE_TIME = 0.80 + 0.06 + 0.12 + 0.30          # partner, staff time, training, devices = 1.28 lakh
RUNNING = 0.18 + 0.07 + 0.48 + 0.075 + 0.02   # ERPNext, n8n, support, champion, labels = 0.83 lakh
ADOPT = [0.60, 0.90, 1.00]  # adoption in years 1, 2, 3                    (R) World Bank: use fell 80%->35% without a champion


def line(name, formula, value):
    print(f"  {name:34} {formula:42} = {value:6.2f}")
    return value


print("\n1) COST OF THE PROBLEM TODAY (first scenario estimate, Rs lakh a year)")
c = [line("Margin at risk (distributor leaves)", f"{T}x{DIST:.0%}x{AT_RISK:.0%}x{GM:.0%}", T * DIST * AT_RISK * GM),
     line("Owner time", "8 h x 50 wk x Rs 500", 8 * 50 * 500 / 1e5),
     line("Timber waste (3 points)", f"{T}x{TIMBER:.0%}x3%", T * TIMBER * 0.03),
     line("Late deductions (45% late)", f"{T}x{DIST:.0%}x45%x{DED:.0%}", T * DIST * 0.45 * DED),
     line("Cash locked in receivables", f"{T}x({DSO0}-{DSO1})/365x{R:.0%}", T * (DSO0 - DSO1) / 365 * R),
     line("Emergency buying", "4/month x 12 x Rs 600", EMERG),
     line("Idle artisans", "8 x 2 h x 50 wk x Rs 35", IDLE)]
print(f"  {'TOTAL':77} = {sum(c):6.2f}   (we claim only about half of this below)")

print("\n2) BENEFITS AT FULL ADOPTION, BASE CASE (Rs lakh a year)")
b = [line("Distributor volume kept", f"{T}x{DIST:.0%}x{AT_RISK:.0%}x{GM:.0%}x{P_KEEP:.0%}", T * DIST * AT_RISK * GM * P_KEEP),
     line("Owner time freed", f"{OWNER_H} h x 50 wk x Rs {OWNER_RATE}", OWNER_H * 50 * OWNER_RATE / 1e5),
     line("Fewer late deductions", f"{T}x{DIST:.0%}x({OTIF1:.0%}-{OTIF0:.1%})x{DED:.0%}", T * DIST * (OTIF1 - OTIF0) * DED),
     line("Less timber waste", f"{T}x{TIMBER:.0%}x{WASTE:.1%}", T * TIMBER * WASTE),
     line("Re-quoting after cost rises", f"{T}x{MAT:.0%}x{COST_RISE:.0%}x{REQUOTE:.0%}", T * MAT * COST_RISE * REQUOTE),
     line("Faster collection (interest)", f"{T}x({DSO0}-{DSO1})/365x{R:.0%}", T * (DSO0 - DSO1) / 365 * R),
     line("Less emergency buying", f"{EMERG:.2f}x{AVOID:.0%}", EMERG * AVOID),
     line("Less idle time", f"{IDLE:.2f}x{AVOID:.0%}", IDLE * AVOID),
     line("Fewer count disputes", f"{PAYROLL:.2f} payroll x{DISPUTE:.0%}", PAYROLL * DISPUTE)]
B = sum(b)
print(f"  {'TOTAL BENEFIT':77} = {B:6.2f}")

print("\n3) COSTS (Rs lakh)")
print(f"  One-time = 0.80 partner + 0.06 staff time + 0.12 training + 0.30 devices = {ONE_TIME:.2f}")
print(f"  Running a year = 0.18 ERPNext + 0.07 n8n + 0.48 support + 0.075 champion + 0.02 labels = {RUNNING:.2f}")

print("\n4) NPV AND PAYBACK")
npv = -ONE_TIME
for y, a in enumerate(ADOPT, 1):
    net = B * a - RUNNING
    pv = net / (1 + R) ** y
    npv += pv
    print(f"  Year {y}: {B:.2f} x {a:.0%} - {RUNNING:.2f} = {net:5.2f}   today's value = {net:.2f} / 1.12^{y} = {pv:5.2f}")
    if y == 1:
        payback = ONE_TIME / (net / 12)
print(f"  NPV (3 years, 12%) = sum of today's values - one-time {ONE_TIME:.2f} = {npv:.2f} lakh")
print(f"  Payback = {ONE_TIME:.2f} / ({B * ADOPT[0] - RUNNING:.2f} / 12 months) = {payback:.1f} months")
print(f"  Cash released once (NOT profit) = {T} x ({DSO0}-{DSO1}) / 365 = {T * (DSO0 - DSO1) / 365:.2f} lakh")

print("\n5) BASELINE FROM THE SIMULATED 220-ORDER HISTORY (k of N)")
for name, k, n in [("On time in full, all orders", 127, 220), ("Delayed by material shortage", 69, 220),
                   ("On time in full, festive Sep-Nov", 20, 61), ("S01 purchase orders late", 67, 182),
                   ("S02 purchase orders late", 3, 28), ("On time in full, distributor C01", 34, 64)]:
    print(f"  {name:34} {k:>4} / {n:<4} = {k / n:6.1%}")

print("\n6) MEASURED LIVE ON OUR SYSTEM")
print(f"  Materials share of demo order: 20,895 / 42,100 = {20895 / 42100:.1%}")
print("  Order -> owner confirms date: 1 min | report -> approval: 17 min avg | 49 good + 1 rejected | 23/23 checks\n")
