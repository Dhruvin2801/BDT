"""Generates the project diagrams as draw.io files (docs/diagrams/*.drawio, editable in diagrams.net)
and renders each to PNG (docs/images/diagrams/*.png) with the diagrams.net viewer in headless Chrome.
Usage: python scripts/make_diagrams.py"""
import html, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
DD = ROOT / "docs" / "diagrams"; DD.mkdir(parents=True, exist_ok=True)
DI = ROOT / "docs" / "images" / "diagrams"; DI.mkdir(parents=True, exist_ok=True)

C = {"people": ("#fdf3e7", "#b7680c"), "chan": ("#eaf2fb", "#2f6db5"), "n8n": ("#fdeaea", "#c0392b"), "erp": ("#e6f2ec", "#1f6f4a"),
     "make": ("#f1e9fb", "#7a3fc2"), "grey": ("#f4f2ee", "#8a847a"), "bad": ("#fbe9e6", "#b43a2e"), "good": ("#e6f2ec", "#1f6f4a"),
     "rule": ("#fff8d6", "#9a7d0a"), "lane": ("#ffffff", "#c9c3b8")}


class D:
    def __init__(s, name): s.name, s.cells, s.n = name, [], 2
    def box(s, label, x, y, w=170, h=56, kind="grey", extra=""):
        f, st = C[kind]; s.n += 1; i = f"c{s.n}"
        s.cells.append(f'<mxCell id="{i}" value="{html.escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;fillColor={f};strokeColor={st};fontSize=12;fontColor=#1c1b19;arcSize=14;{extra}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i
    def group(s, label, x, y, w, h, kind="lane", extra=""):
        return s.box(label, x, y, w, h, kind, "verticalAlign=top;align=left;spacingLeft=10;spacingTop=6;fontStyle=1;fontSize=13;dashed=0;" + extra)
    def text(s, label, x, y, w=200, h=30, size=16, bold=1):
        s.n += 1
        s.cells.append(f'<mxCell id="c{s.n}" value="{html.escape(label)}" style="text;html=1;align=left;verticalAlign=middle;fontSize={size};fontStyle={bold};fontColor=#1c1b19;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    def edge(s, a, b, label="", dashed=False, color="#6f6b64", lr=False):
        s.n += 1
        s.cells.append(f'<mxCell id="c{s.n}" value="{html.escape(label)}" style="edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor={color};fontSize=10;fontColor=#4a463f;labelBackgroundColor=#ffffff;{"dashed=1;" if dashed else ""}{"exitX=1;exitY=0.5;entryX=0;entryY=0.5;" if lr else ""}" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    def xml(s):
        body = "".join(s.cells)
        return f'<mxfile host="generator"><diagram name="{s.name}" id="{s.name}"><mxGraphModel grid="0" page="0" background="#ffffff"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>'


def architecture():
    d = D("architecture"); d.text("Shivalik system architecture: who uses what, and where data lives", 20, 0, 900)
    cols = [(20, "People"), (260, "How they use it"), (560, "Automation: n8n on Render"), (900, "Records: ERPNext on Frappe Cloud")]
    for x, t in cols: d.text(t, x, 40, 280, 24, 13)
    P = {k: d.box(l, 20, 80 + i * 80, 200, 56, "people") for i, (k, l) in enumerate(
        [("dist", "Distributor (buyer)"), ("sup", "Supplier (timber, hardware)"), ("own", "Owner – Raj Sharma"), ("svr", "Supervisor – Ravi Kumar (champion)"), ("art", "Artisans (11)"), ("exp", "Exporter / EU importer")])}
    CH = {k: d.box(l, 260, 80 + i * 80, 240, 56, "chan" if k != "make" else "make") for i, (k, l) in enumerate(
        [("api", "Order API + status link (N1)"), ("form", "Signed supplier form, no login (N2)"), ("tg", "Telegram bot @bdtgrp_bot (all roles)"), ("pa", "Power Apps phone app (PA1–PA3)"), ("web", "Web pages: dashboard, lot passport, EUDR pack, statement"), ("make", "Make.com – 09:00 daily trigger (N5)")])}
    n8 = d.group("n8n 2.42.7 · 25 workflows · Render free tier", 560, 80, 300, 530, "n8n")
    for i, l in enumerate(["N1 order intake + date check (R1, R5)", "N2 supplier confirmation + late alert (R2)", "N3 progress → supervisor approval (R4)", "N4 dispatch notice + timber lots (R3)", "N5 owner morning digest", "P1 money: dues reminders, cost alert, profit/order", "P2 EUDR pack, adoption watch", "P3 cash forecast, piece-rate wages, scorecard"]):
        d.box(l, 575, 120 + i * 60, 270, 46, "grey")
    db = d.box("Supabase Postgres (schema shivalik) – n8n's own data", 560, 630, 300, 46, "grey")
    erp = d.group("ERPNext v16 + India Compliance", 900, 80, 260, 530, "erp")
    for i, l in enumerate(["Selling: Sales Order, Delivery Note, Sales Invoice", "Buying: Purchase Order, Receipt, Item Price", "Manufacturing: BOM, Work Order, Job Card", "Stock: Batch = timber lot passport", "Quality Inspection (moisture)", "HR: Employee ↔ Telegram ID, role", "Custom fields for rules R1–R5"]):
        d.box(l, 915, 120 + i * 60, 230, 46, "good")
    for a, b in [("dist", "api"), ("sup", "form"), ("own", "tg"), ("svr", "tg"), ("art", "tg"), ("art", "pa"), ("own", "web"), ("exp", "web")]: d.edge(P[a], CH[b], lr=True)
    for k in CH: d.edge(CH[k], n8, lr=True)
    d.edge(n8, erp, "REST API (token)", color="#1f6f4a"); d.edge(n8, db, "", dashed=True)
    return d


def asis_tobe():
    d = D("asis_tobe"); d.text("Order to cash: before (AS-IS) and after (TO-BE)", 20, 0, 800)
    a = ["Order arrives on WhatsApp / phone", "Owner promises a date from memory", "Shortage found at cutting", "Supplier delay found on due date", "Artisans report counts verbally", "Invoice typed; nobody tracks the due date", "Payment chased when cash runs out"]
    b = ["Order via API / form → draft order, no date yet", "System checks material + capacity, suggests date; owner confirms (R1, R5)", "Shortages become purchase orders at once", "Supplier confirms on a phone form; late → owner alert + backup (R2)", "Artisan taps count; supervisor approves before posting (R4)", "Dispatch notice lists timber lots; EUDR pack (R3)", "Day 15 / 45 reminders with MSMED interest; owner approves"]
    d.group("AS-IS (today)", 10, 40, 330, 50 + 70 * len(a), "bad"); d.group("TO-BE (with the system)", 380, 40, 400, 50 + 70 * len(b), "good")
    pa = pb = None
    for i, (x, y) in enumerate(zip(a, b)):
        ia = d.box(x, 30, 80 + i * 70, 290, 50, "grey"); ib = d.box(y, 400, 80 + i * 70, 360, 50, "grey")
        if pa: d.edge(pa, ia); d.edge(pb, ib)
        pa, pb = ia, ib
    return d


def order_flow():
    d = D("order_flow"); d.text("TO-BE order-to-cash flow across people and systems (swimlanes)", 20, 0, 900)
    lanes = ["Distributor", "System (n8n + ERPNext)", "Owner", "Supplier", "Shop floor (artisan → supervisor)"]
    for i, l in enumerate(lanes): d.group(l, 10, 40 + i * 120, 1720, 110, "lane")
    L = lambda i: 70 + i * 120
    k = {}
    k["o"] = d.box("Places order (N1)", 200, L(0), 150, 46, "people")
    k["chk"] = d.box("Draft order, material + capacity check", 380, L(1), 170, 46, "chan")
    k["dec"] = d.box("Confirms or changes date (R1, R5)", 380, L(2), 170, 46, "people")
    k["po"] = d.box("Shortage → Purchase Order", 580, L(1), 160, 46, "chan")
    k["sc"] = d.box("Confirms date on phone form (R2)", 580, L(3), 160, 46, "people")
    k["late"] = d.box("Late? backup supplier: Switch / Keep", 780, L(2), 170, 46, "bad")
    k["wo"] = d.box("Work orders + job cards", 780, L(1), 160, 46, "chan")
    k["rep"] = d.box("Artisan reports count → supervisor approves (R4)", 950, L(4), 190, 46, "people")
    k["dn"] = d.box("Dispatch + timber lots + EUDR pack (R3)", 1170, L(1), 170, 46, "chan")
    k["st"] = d.box("Sees confirmed date + dispatch notice", 1170, L(0), 170, 46, "people")
    k["inv"] = d.box("Invoice; day 15/45 reminder", 1380, L(1), 160, 46, "chan")
    k["ap"] = d.box("Approves reminder → statement link", 1380, L(2), 170, 46, "people")
    k["pay"] = d.box("Pays (MSMED interest shown)", 1580, L(0), 130, 46, "good")
    for a, b in [("o", "chk"), ("chk", "dec"), ("dec", "po"), ("po", "sc"), ("sc", "late"), ("po", "wo"), ("wo", "rep"), ("rep", "dn"), ("dn", "st"), ("dn", "inv"), ("inv", "ap"), ("ap", "pay")]:
        d.edge(k[a], k[b])
    return d


def problem_map():
    d = D("problem_map"); d.text("Research problems → what we built → design rule", 20, 0, 900)
    rows = [("#1 Cash stuck in late payments", "P1a dues reminders + MSMED statement; P3a 13-week cash forecast", "R5"),
            ("#2 Margins lost to rising input costs", "P1b cost alert (>10%) + profit per order", "R5"),
            ("#3 Owner is the bottleneck", "N5 09:00 digest, owner dashboard, Telegram decisions", "R5"),
            ("#5 Buyers ask where timber came from (EUDR)", "Lot passport + QR, N4 dispatch lots, P2a EUDR pack", "R3"),
            ("#6 Late delivery, dates from memory", "N1 material + capacity check before any date", "R1"),
            ("Supplier delays found too late", "N2 signed confirmation form + late alert + backup", "R2"),
            ("Work in progress invisible; count disputes", "N3 / Power Apps counts, supervisor approves; P3b piece-rate wages", "R4"),
            ("Proving the change works", "P3c before/after scorecard measured live", "–"),
            ("#8 Staff stop using the system", "P2b adoption watch + named champion", "–"),
            ("Cheap consumables (screws, sandpaper)", "Manual two-bin, deliberately NOT in ERP", "R6")]
    for i, (p, f, r) in enumerate(rows):
        y = 50 + i * 66
        a = d.box(p, 20, y, 300, 50, "bad"); b = d.box(f, 380, y, 380, 50, "chan"); c = d.box(r, 820, y, 70, 50, "rule", "fontStyle=1;")
        d.edge(a, b); d.edge(b, c)
    return d


def render(diagrams):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        for dg in diagrams:
            x = dg.xml(); (DD / f"{dg.name}.drawio").write_text(x, encoding="utf-8")
            cfg = html.escape(json.dumps({"xml": x, "toolbar": "", "highlight": "none", "nav": False, "resize": True}))
            page = f'<html><body style="margin:0;background:#fff"><div id="g" class="mxgraph" data-mxgraph="{cfg}"></div><script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>'
            pg = br.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=2)
            pg.set_content(page); pg.wait_for_selector("#g svg", timeout=60000); pg.wait_for_timeout(1500)
            pg.locator("#g svg").first.screenshot(path=str(DI / f"{dg.name}.png")); print("diagram", dg.name); pg.close()
        br.close()


if __name__ == "__main__":
    render([architecture(), asis_tobe(), order_flow(), problem_map()])
