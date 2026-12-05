"""Exports economics (from scripts/cost_benefit.py), image sizes and renders charts for the Word report."""
import sys, json, pathlib, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'scripts'))
import cost_benefit as cb
R = [cb.compute(i) for i in range(3)]; base, torn = cb.tornado()
E = {"scen": cb.SC, "inputs": [{"key": k, "label": l, "vals": v, "unit": u, "src": s} for k, l, v, u, s in cb.INPUTS],
     "ben": [{"label": b[0], "formula": b[2].replace('{', '').replace('}', ''), "feature": b[3], "kpi": b[4], "vals": [r['ben'][i] for r in R]} for i, b in enumerate(cb.BEN)],
     "one": [{"label": o[0], "vals": [r['one'][i] for r in R]} for i, o in enumerate(cb.ONE)],
     "run": [{"label": o[0], "vals": [r['run'][i] for r in R]} for i, o in enumerate(cb.RUN)],
     "tot": [{"B": r['B'], "O": r['O'], "R": r['R'], "yrs": r['yrs'], "npv": r['npv'], "pay": r['pay'], "roi": r['roi'], "freed": r['freed'], "ramp": [r['v']['y1'], r['v']['y2'], r['v']['y3']]} for r in R],
     "tornado": [{"label": a, "lo": b, "hi": c, "sw": d} for a, b, c, d in torn]}
c = R[0]; df = [1 / 1.12 ** k for k in (1, 2, 3)]
E["breakeven_cons_benefit"] = (c['O'] + sum(c['R'] * d for d in df)) / sum(c['v'][k] * d for k, d in zip(('y1', 'y2', 'y3'), df))
b = R[1]; E["dcf_base"] = [{"year": 0, "cf": -b['O'], "df": 1, "pv": -b['O']}] + [{"year": k + 1, "cf": b['yrs'][k], "df": df[k], "pv": b['yrs'][k] * df[k]} for k in range(3)]
(ROOT / 'report_build' / 'econ.json').write_text(json.dumps(E, indent=1, ensure_ascii=False), encoding='utf-8')
# image sizes for aspect ratios
sizes = {}
for p in (ROOT / 'docs' / 'images').rglob('*.png'):
    with Image.open(p) as im: sizes[p.relative_to(ROOT).as_posix()] = im.size
(ROOT / 'report_build' / 'sizes.json').write_text(json.dumps(sizes), encoding='utf-8')
# charts
plt.rcParams.update({'font.family': 'Arial', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#8a847a'})
D = ROOT / 'docs' / 'images' / 'charts'; D.mkdir(exist_ok=True)
G, T, A, Rr, M = '#1F6F4A', '#9A5B2E', '#B7680C', '#B43A2E', '#8a847a'
bb = sorted(E['ben'], key=lambda x: x['vals'][1])
fig, ax = plt.subplots(figsize=(8, 4.2)); ax.barh([x['label'] for x in bb], [x['vals'][1] for x in bb], color=G)
for i, x in enumerate(bb): ax.text(x['vals'][1] + 0.03, i, f"₹{x['vals'][1]:.2f}", va='center', fontsize=9)
ax.set_xlabel('₹ lakh per year (base case, full adoption)'); ax.set_title('Annual benefit by line – base case', loc='left', fontweight='bold'); fig.tight_layout(); fig.savefig(D / 'benefits_base.png', dpi=200); plt.close()
fig, ax = plt.subplots(figsize=(8, 4))
for s, col, t in zip(range(3), [Rr, G, T], E['scen']):
    tt = E['tot'][s]; cum = [-tt['O']]
    for m in range(36): cum.append(cum[-1] + tt['yrs'][m // 12] / 12)
    ax.plot(range(37), cum, color=col, lw=2.2, label=f"{t} (NPV ₹{tt['npv']:.1f} lakh)")
ax.axhline(0, color=M, lw=0.8); ax.set_xlabel('Months after go-live'); ax.set_ylabel('Cumulative net benefit, ₹ lakh'); ax.set_xticks(range(0, 37, 6))
ax.set_title('Cumulative net benefit over 3 years', loc='left', fontweight='bold'); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(D / 'cumulative.png', dpi=200); plt.close()
tr = sorted(E['tornado'], key=lambda x: x['sw']); bn = E['tot'][1]['npv']
fig, ax = plt.subplots(figsize=(8, 4.4))
for i, x in enumerate(tr): ax.barh(i, x['lo'] - bn, left=bn, color=Rr, alpha=.85); ax.barh(i, x['hi'] - bn, left=bn, color=G, alpha=.85)
ax.set_yticks(range(len(tr))); ax.set_yticklabels([x['label'] for x in tr], fontsize=9); ax.axvline(bn, color='#1c1b19', lw=1)
ax.set_xlabel('3-year NPV, ₹ lakh (red = conservative value, green = optimistic value)'); ax.set_title(f'Sensitivity of base-case NPV (₹{bn:.2f} lakh)', loc='left', fontweight='bold'); fig.tight_layout(); fig.savefig(D / 'tornado.png', dpi=200); plt.close()
ph = [('0 Rules first', 1, 2), ('1 Records (items, BOMs, yields, stock)', 3, 6), ('2 Orders and buying (N1, N2)', 7, 9), ('3 Shop floor (N3, wages, dashboard)', 10, 13), ('4 Money (reminders, cash, costing)', 14, 16), ('5 Export readiness (EUDR, GST)', 17, 20), ('6 Sustain (scorecard reviews)', 21, 26)]
fig, ax = plt.subplots(figsize=(8, 3.6)); cols = [M, T, G, G, A, '#2f6db5', M]
for i, (n, a, z) in enumerate(ph): ax.barh(i, z - a + 1, left=a - 1, color=cols[i]); ax.text(z + 0.2, i, f'wk {a}–{z}' if i < 6 else 'ongoing', va='center', fontsize=8)
ax.set_yticks(range(len(ph))); ax.set_yticklabels([p[0] for p in ph], fontsize=9); ax.invert_yaxis(); ax.set_xlabel('Weeks'); ax.set_xlim(0, 29)
ax.set_title('Phased rollout for a real workshop', loc='left', fontweight='bold'); fig.tight_layout(); fig.savefig(D / 'roadmap.png', dpi=200); plt.close()
k = [('On-time in-full', 57.7, 85), ('Orders not delayed by shortage', 68.6, 90), ('Stock accuracy', 70, 95), ('Lots traceable', 0, 100), ('Supplier dates in writing', 0, 100)]
fig, ax = plt.subplots(figsize=(8, 3.4)); y = np.arange(len(k))
ax.barh(y + 0.18, [x[1] for x in k], height=0.34, color=M, label='Before'); ax.barh(y - 0.18, [x[2] for x in k], height=0.34, color=G, label='Target')
ax.set_yticks(y); ax.set_yticklabels([x[0] for x in k]); ax.set_xlabel('%'); ax.set_xlim(0, 105); ax.invert_yaxis(); ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=2)
ax.set_title('Key KPIs: baseline vs target', loc='left', fontweight='bold'); fig.tight_layout(); fig.savefig(D / 'kpi.png', dpi=200); plt.close()
with Image.open(D / 'kpi.png') as im: pass
sizes.update({p.relative_to(ROOT).as_posix(): Image.open(p).size for p in D.glob('*.png')})
(ROOT / 'report_build' / 'sizes.json').write_text(json.dumps(sizes), encoding='utf-8')
print('data + charts ok;', len(sizes), 'images')
