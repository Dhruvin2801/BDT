# Builds reports/Shivalik_BDT_Presentation.pptx  (python report_build/make_deck.py)
# 12 main slides (~12-13 min with live demo) + linked appendix, consulting style.
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = lambda p: os.path.join(ROOT, 'docs', 'images', p)
OUT = os.path.join(ROOT, 'reports', 'Shivalik_BDT_Presentation.pptx')

def rgb(h): return RGBColor.from_string(h)
BG, INK, WOOD, WOOD2, SAND, CARD = 'FBF8F3', '2B2118', '7A4A26', 'A86B3C', 'F3EAE0', 'FFFFFF'
MUTED, LINE, GOOD, BAD, GOLD = '7D6E62', 'E4D8CB', '2E7D5B', 'B8432F', 'C9962B'
HF, BF = 'Georgia', 'Segoe UI'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
LINKS = []          # (shape, key)
SL = {}             # key -> slide

def box(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=0.75, radius=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ''
    return sh

def text(s, x, y, w, h, t, size=12, bold=False, color=INK, align='l', font=BF, anchor='t', italic=False, shape=None, spacing=None):
    sh = shape or s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = sh.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.06); tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        if spacing: p.space_after = Pt(spacing)
        # runs: list of (text, overrides) or plain string with **bold** segments
        segs = ln if isinstance(ln, tuple) else (ln,)
        for seg in segs:
            parts = seg.split('**')
            for j, part in enumerate(parts):
                if not part: continue
                r = p.add_run(); r.text = part
                f = r.font; f.size = Pt(size); f.name = font; f.italic = italic
                f.bold = bold or (j % 2 == 1); f.color.rgb = rgb(color)
    return sh

def card(s, x, y, w, h, fill=CARD, line=LINE, accent=None):
    c = box(s, x, y, w, h, fill, line, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    if accent: box(s, x + 0.12, y, w - 0.24, 0.05, accent)
    return c

def picture(s, path, x, y, w, h, border=True):
    iw, ih = Image.open(path).size
    r = min(w / iw, h / ih); pw, ph = iw * r, ih * r
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pic = s.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border: pic.line.color.rgb = rgb(LINE); pic.line.width = Pt(0.75)
    return pic

def circle(s, x, y, d, fill, label, size=12, color='FFFFFF'):
    c = box(s, x, y, d, d, fill, None, MSO_SHAPE.OVAL)
    text(s, 0, 0, 0, 0, label, size, True, color, 'c', anchor='m', shape=c)
    c.text_frame.margin_left = c.text_frame.margin_right = 0
    return c

def arrow(s, x, y, w, h, fill=WOOD2):
    return box(s, x, y, w, h, fill, None, MSO_SHAPE.RIGHT_ARROW)

def table(s, x, y, w, rows, colw, size=10, head=WOOD, rowh=0.32, bold_first=False):
    nr, nc = len(rows), len(rows[0])
    gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr)).table
    tot = sum(colw)
    for j, cw in enumerate(colw): gt.columns[j].width = Inches(w * cw / tot)
    for i, row in enumerate(rows):
        gt.rows[i].height = Inches(0.4 if i == 0 else rowh)
        for j, val in enumerate(row):
            c = gt.cell(i, j); c.fill.solid()
            c.fill.fore_color.rgb = rgb(head if i == 0 else (CARD if i % 2 else 'F8F2EA'))
            c.margin_left = c.margin_right = Inches(0.07); c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            text(s, 0, 0, 0, 0, str(val), size, i == 0 or (bold_first and j == 0),
                 'FFFFFF' if i == 0 else INK, shape=c)
    return gt

# ---------- chrome ----------
NAV = [('PROBLEM', 'problem'), ('DESIGN', 'rules'), ('SOLUTION', 'arch'), ('DEMO', 'demo'),
       ('VALUE', 'value'), ('PLAN', 'plan'), ('APPENDIX', 'appx')]
PAGE = [0]

def base(key, kicker, title, sub=None, section=None, notes=None):
    s = prs.slides.add_slide(BLANK); SL[key] = s; PAGE[0] += 1
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(BG)
    box(s, 0, 0, 0.12, 7.5, WOOD)
    text(s, 0.45, 0.2, 5, 0.3, kicker, 9, True, WOOD2)
    # nav
    x = 13.333 - 0.4
    for lab, k in reversed(NAV):
        w = 0.12 + 0.085 * len(lab)
        x -= w + 0.06
        on = (section == lab)
        b = box(s, x, 0.19, w, 0.27, WOOD if on else None, None if on else LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        text(s, 0, 0, 0, 0, lab, 7.5, True, 'FFFFFF' if on else MUTED, 'c', anchor='m', shape=b)
        b.text_frame.margin_left = b.text_frame.margin_right = 0
        LINKS.append((b, k))
    text(s, 0.45, 0.55, 12.4, 0.7, title, 27, True, INK, font=HF)
    if sub: text(s, 0.47, 1.25, 12.4, 0.4, sub, 13.5, False, MUTED)
    # footer
    box(s, 0.45, 7.0, 12.45, 0.01, LINE)
    text(s, 0.45, 7.05, 8, 0.3, 'Shivalik Woodcraft Works  ·  BDT Topic 11: Digitizing local manufacturing through cloud ERP', 8, False, MUTED)
    text(s, 12.2, 7.05, 0.7, 0.3, str(PAGE[0]), 8, True, MUTED, 'r')
    if notes: s.notes_slide.notes_text_frame.text = notes
    return s

def chip(s, x, y, label, key, w=None):
    w = w or (0.25 + 0.075 * len(label))
    b = box(s, x, y, w, 0.3, SAND, WOOD2, MSO_SHAPE.ROUNDED_RECTANGLE, lw=0.75, radius=0.5)
    text(s, 0, 0, 0, 0, '▸ ' + label, 8.5, True, WOOD, 'c', anchor='m', shape=b)
    b.text_frame.margin_left = b.text_frame.margin_right = 0
    LINKS.append((b, key)); return w

def chips(s, items):
    x = 12.9
    ws = [0.25 + 0.075 * len(l) + 2 for l, _ in items]
    for l, k in reversed(items):
        w = 0.35 + 0.072 * len(l); x -= w + 0.08
        chip(s, x, 6.6, l, k, w)

def appx(key, code, title, sub, back, notes=None):
    s = base(key, f'APPENDIX {code}', f'{code} · {title}', sub, 'APPENDIX', notes)
    b = box(s, 0.45, 6.6, 1.55, 0.3, WOOD, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    text(s, 0, 0, 0, 0, '◂ Back to slide', 8.5, True, 'FFFFFF', 'c', anchor='m', shape=b); LINKS.append((b, back))
    b = box(s, 2.1, 6.6, 1.45, 0.3, None, WOOD2, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    text(s, 0, 0, 0, 0, 'Appendix index', 8.5, True, WOOD, 'c', anchor='m', shape=b); LINKS.append((b, 'appx'))
    return s

# =====================================================================
# 1 TITLE
s = prs.slides.add_slide(BLANK); SL['title'] = s; PAGE[0] += 1
s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(BG)
box(s, 0, 0, 5.2, 7.5, WOOD)
for i in range(9):  # wood-grain lines
    box(s, 0.35, 0.9 + i * 0.68, 4.5 - (i % 3) * 0.9, 0.025, WOOD2)
text(s, 0.55, 5.35, 4.3, 0.4, 'GROUP PROJECT · TOPIC 11', 11, True, 'F3E3D2')
text(s, 0.55, 5.75, 4.4, 1.0, ['Building Digital Transformation', 'MBA (Business Analytics) · Trimester V · NMIMS', 'Faculty: Prof. Sumant Devasthali'], 10.5, False, 'F3E3D2')
text(s, 5.75, 1.25, 7, 0.35, 'DIGITIZING LOCAL MANUFACTURING THROUGH CLOUD ERP', 11, True, WOOD2)
text(s, 5.72, 1.7, 7.4, 1.9, ['One order, one record,', 'no guesswork'], 38, True, INK, font=HF)
text(s, 5.75, 3.55, 7, 0.9, 'How a 14-person wood workshop in Saharanpur moves from notebooks and phone calls to a live cloud ERP, without taking decisions away from people.', 14, False, MUTED)
stats = [('57.7%', 'on time today'), ('6', 'rules, 6 modules'), ('4.3 mo', 'payback'), ('23/23', 'live tests pass')]
for i, (n, l) in enumerate(stats):
    x = 5.75 + i * 1.82
    card(s, x, 4.75, 1.68, 1.15, accent=WOOD)
    text(s, x, 4.9, 1.68, 0.5, n, 22, True, WOOD, 'c', font=HF)
    text(s, x, 5.42, 1.68, 0.4, l, 9.5, False, MUTED, 'c')
text(s, 5.75, 6.35, 7.2, 0.4, 'Live prototype: ERPNext · n8n · Telegram + AI · Power Apps · Make.com', 10, True, WOOD)
s.notes_slide.notes_text_frame.text = '0:00-0:30. Introduce the group and the topic. One line: we built and tested a live system, not a concept.'

# 2 ANSWER FIRST
s = base('exec', 'THE ANSWER FIRST', 'Rules and one shared record, not a big ERP project',
         'We fixed the hand-offs that fail, kept every decision with a person, and proved it on a live system.', None,
         '0:30-1:30. Problem, what we built, what it is worth. Everything after this slide is the proof.')
cols = [('THE PROBLEM', BAD, '57.7%', 'of orders ship on time and in full', ['Dates promised from memory', 'Shortages found at the cutting bench', 'Buyers pay in ~60 days', 'Costs the firm **₹13.1 lakh a year**']),
        ('WHAT WE BUILT', WOOD, '1 record', 'ERPNext, with 6 automated modules', ['n8n enforces six business rules', 'Staff use Telegram (Hindi + AI) or Power Apps', 'Suppliers confirm on a phone link', 'Owner gets a 09:00 digest']),
        ('WHAT IT IS WORTH', GOOD, '₹11.06 L', '3-year NPV at 12%, base case', ['₹7.29 lakh benefit a year', '₹1.28 lakh one-time, ₹0.83 lakh a year to run', 'Pays back in **4.3 months**', '₹7.4 lakh cash released once'])]
for i, (h, col, big, cap, pts) in enumerate(cols):
    x = 0.45 + i * 4.2
    card(s, x, 1.85, 3.95, 4.5, accent=col)
    text(s, x + 0.3, 2.05, 3.4, 0.3, h, 10, True, col)
    text(s, x + 0.3, 2.4, 3.4, 0.75, big, 36, True, INK, font=HF)
    text(s, x + 0.3, 3.15, 3.4, 0.4, cap, 11, False, MUTED)
    box(s, x + 0.3, 3.65, 3.35, 0.01, LINE)
    for j, p in enumerate(pts):
        box(s, x + 0.32, 3.93 + j * 0.55, 0.09, 0.09, col, None, MSO_SHAPE.OVAL)
        text(s, x + 0.5, 3.8 + j * 0.55, 3.2, 0.5, p, 12)
    if i < 2: arrow(s, x + 3.98, 3.9, 0.2, 0.35)
box(s, 0.45, 6.5, 12.45, 0.38, SAND, None, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.5
text(s, 0.45, 6.5, 12.45, 0.38, 'Proven live: one real order ran from intake to payment  ·  23 of 23 end-to-end checks pass  ·  running cost under ₹1 lakh a year', 11, True, WOOD, 'c', anchor='m')

# 3 THE WORKSHOP TODAY
s = base('problem', '01 · THE PROBLEM', 'Shivalik runs on memory, notebooks and phone calls',
         'A typical Saharanpur unit: skilled, busy, and blind to what is coming next.', 'PROBLEM',
         '1:30-2:30. Paint the picture. Hypothetical firm, synthetic data, but every number is grounded in research (A1).')
card(s, 0.45, 1.85, 4.1, 4.6, SAND, None)
text(s, 0.75, 2.05, 3.6, 0.3, 'THE FIRM', 10, True, WOOD)
text(s, 0.75, 2.35, 3.6, 0.6, 'Shivalik Woodcraft Works', 20, True, INK, font=HF)
prof = [('Where', 'Saharanpur, India’s wood-carving cluster'), ('People', '14: owner, supervisor, accountant, 11 artisans'),
        ('Size', '≈ ₹1.8 crore turnover'), ('Buyer', 'One distributor (C01) = 70% of revenue'), ('Records', 'Notebooks, WhatsApp, the owner’s memory')]
for j, (a, b) in enumerate(prof):
    text(s, 0.75, 3.1 + j * 0.62, 1.0, 0.5, a, 10.5, True, WOOD2)
    text(s, 1.75, 3.1 + j * 0.62, 2.7, 0.6, b, 11)
kp = [('57.7%', 'orders on time and in full'), ('31%', 'of orders delayed by a shortage nobody saw'), ('37%', 'of timber trader S01’s deliveries late'),
      ('60 days', 'for buyers to pay'), ('12 h', 'a week the owner spends on calls'), ('0%', 'of timber lots traceable to origin')]
for i, (n, l) in enumerate(kp):
    x, y = 4.8 + (i % 3) * 2.72, 1.85 + (i // 3) * 1.75
    card(s, x, y, 2.55, 1.58)
    box(s, x, y + 0.2, 0.06, 1.18, BAD)
    text(s, x + 0.2, y + 0.18, 2.3, 0.6, n, 28, True, BAD, font=HF)
    text(s, x + 0.2, y + 0.82, 2.25, 0.7, l, 11, False, INK)
box(s, 4.8, 5.45, 7.99, 1.0, INK, None, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.12
text(s, 5.05, 5.5, 2.5, 0.9, '₹13.1 lakh', 28, True, 'F3C98B', anchor='m', font=HF)
text(s, 7.6, 5.5, 5.1, 0.9, 'a year lost to this way of working: more than 7% of turnover, in a business with a 16% gross margin.', 12, False, 'FFFFFF', anchor='m')
chips(s, [('A1 Research', 'a1'), ('A2 Process map', 'a2')])

# 4 ROOT CAUSE CHAIN
s = base('chain', '01 · THE PROBLEM', 'Each hand-off passes the problem to the next person',
         'The real cause is not effort. It is that nothing is checked, written down or shared.', 'PROBLEM',
         '2:30-3:15. Walk the chain left to right. Then: some of this is not the firm’s fault, it is missing institutions (course concept). Our solution has to fill those gaps itself.')
chain = [('Date promised from memory', 'No stock or capacity check', '31% delayed'), ('Shortage found at cutting', 'Stock counted by eye', 'Rush buys ₹600 each'),
         ('Supplier late, found on the day', 'Dates agreed by phone', 'S01 late 37%'), ('Late delivery, distributor deducts', '3% deduction per late order', '30% volume at risk'),
         ('Payment arrives late', 'No ageing, no reminders', '60 debtor days')]
for i, (h, why, num) in enumerate(chain):
    x = 0.45 + i * 2.5
    sh = box(s, x, 1.95, 2.42, 1.35, WOOD if i == 0 else (WOOD2 if i < 4 else BAD), None, MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    sh.adjustments[0] = 0.25
    text(s, x + (0.25 if i else 0.15), 1.95, 1.85, 1.35, h, 12, True, 'FFFFFF', 'c', anchor='m')
    text(s, x + 0.05, 3.45, 2.35, 0.35, num, 15, True, BAD, 'c', font=HF)
    text(s, x + 0.1, 3.85, 2.2, 0.5, why, 10.5, False, MUTED, 'c')
text(s, 0.45, 4.55, 8, 0.35, 'WHY A SMALL FIRM CANNOT FIX THIS ALONE: INSTITUTIONAL VOIDS', 10, True, WOOD)
voids = [('Supplier promises are verbal', 'Signed confirmation link (R2)'), ('Payment rules are not enforced', 'Reminders + MSMED interest statement'),
         ('No affordable origin certification', 'Lot passport + EUDR pack (R3)'), ('No IT staff or support market', 'Cloud tools, a named champion')]
for i, (v, f) in enumerate(voids):
    x = 0.45 + i * 3.13
    card(s, x, 4.95, 3.0, 1.5)
    text(s, x + 0.2, 5.05, 2.6, 0.6, v, 12, True, INK)
    box(s, x + 0.2, 5.68, 2.6, 0.01, LINE)
    text(s, x + 0.2, 5.75, 2.65, 0.6, ('→ ', f), 11, False, GOOD)
chips(s, [('A3 Institutional voids', 'a3')])

# 5 SIX RULES
s = base('rules', '02 · DESIGN', 'Six rules first: the system checks and suggests, people decide',
         'We agreed the rules before choosing any software. Every automation enforces one of them.', 'DESIGN',
         '3:15-4:00. Research says ERP projects fail when process is not fixed first (Christofi 2013) and use fades without a champion (World Bank). So rules first, tools second. R6 shows we chose what NOT to automate.')
rules = [('R1', 'No date before a check', 'Orders stay draft until material and capacity are checked'),
         ('R2', 'Suppliers confirm in writing', 'Signed phone link; if late, a backup supplier is offered'),
         ('R3', 'Every timber lot traceable', 'Each batch carries a lot passport: species, origin, GPS, moisture'),
         ('R4', 'Artisans report, supervisor approves', 'Nothing is posted (or paid) until the supervisor taps Approve'),
         ('R5', 'The system suggests, the owner decides', 'Dates, supplier switches and reminders need one owner tap'),
         ('R6', 'Cheap consumables stay manual', 'Two-bin system for glue and screws: deliberately not in the ERP')]
for i, (r, h, d) in enumerate(rules):
    x, y = 0.45 + (i % 3) * 4.2, 1.9 + (i // 3) * 2.3
    grey = r == 'R6'
    card(s, x, y, 3.95, 2.1, 'F4F1EC' if grey else CARD)
    circle(s, x + 0.25, y + 0.28, 0.72, MUTED if grey else WOOD, r, 16)
    text(s, x + 1.1, y + 0.25, 2.75, 0.85, h, 15, True, INK, font=HF, anchor='m')
    text(s, x + 0.25, y + 1.18, 3.5, 0.85, d, 11.5, False, MUTED)

# 6 ARCHITECTURE
s = base('arch', '03 · SOLUTION', 'Everyone gets their own channel; ERPNext is the one record',
         'Only n8n talks to ERPNext, so every rule is enforced in one place.', 'SOLUTION',
         '4:00-5:00. Read top to bottom: people, their channel, the rule engine, the record. Point out: no app installs for suppliers, Hindi buttons and voice for artisans, AI is read-only.')
people = [('Distributor', 'Order API + status link'), ('Suppliers', 'Signed phone link, no login'), ('Artisans', 'Telegram bot, Hindi, voice'),
          ('Supervisor', 'Approve / Reject buttons'), ('Office staff', 'Power Apps (Microsoft sign-in)'), ('Owner', 'Dashboard + 09:00 digest')]
text(s, 0.45, 1.85, 1.3, 0.3, 'PEOPLE', 9, True, MUTED)
text(s, 0.45, 2.75, 1.3, 0.3, 'CHANNEL', 9, True, MUTED)
for i, (p, c) in enumerate(people):
    x = 1.7 + i * 1.88
    b = box(s, x, 1.8, 1.75, 0.5, SAND, None, MSO_SHAPE.ROUNDED_RECTANGLE); b.adjustments[0] = 0.3
    text(s, 0, 0, 0, 0, p, 11.5, True, WOOD, 'c', anchor='m', shape=b)
    box(s, x + 0.86, 2.32, 0.02, 0.3, WOOD2)
    card(s, x, 2.62, 1.75, 0.78)
    text(s, x + 0.05, 2.62, 1.65, 0.78, c, 10.5, False, INK, 'c', anchor='m')
    box(s, x + 0.86, 3.42, 0.02, 0.35, WOOD2)
eng = box(s, 1.7, 3.8, 11.13, 1.05, WOOD, None, MSO_SHAPE.ROUNDED_RECTANGLE); eng.adjustments[0] = 0.15
text(s, 1.95, 3.85, 3, 0.95, ['n8n', 'rule engine'], 15, True, 'FFFFFF', anchor='m', font=HF)
mods = ['1 Order promise', '2 Supplier confirm', '3 Shop floor', '4 Traceability', '5 Money', '6 Owner view + AI']
for i, m in enumerate(mods):
    b = box(s, 3.6 + i * 1.53, 4.05, 1.45, 0.55, 'FFFFFF', None, MSO_SHAPE.ROUNDED_RECTANGLE); b.adjustments[0] = 0.3
    text(s, 0, 0, 0, 0, m, 9.5, True, WOOD, 'c', anchor='m', shape=b)
text(s, 0.45, 4.15, 1.3, 0.3, 'AUTOMATION', 9, True, MUTED)
box(s, 7.25, 4.87, 0.03, 0.35, WOOD2)
db = box(s, 1.7, 5.25, 11.13, 0.85, INK, None, MSO_SHAPE.ROUNDED_RECTANGLE); db.adjustments[0] = 0.2
text(s, 1.95, 5.25, 10.7, 0.85, [('ERPNext v16 (Frappe Cloud)  ', '·  orders, stock, BOMs, job cards, lots, invoices, payments')], 14, True, 'FFFFFF', anchor='m')
text(s, 0.45, 5.5, 1.3, 0.3, 'RECORD', 9, True, MUTED)
side = [('Make.com', 'triggers the 09:00 digest'), ('Google Gemini', 'AI answers, read-only'), ('Running cost', 'under ₹1 lakh a year')]
for i, (a, b2) in enumerate(side):
    text(s, 1.7 + i * 3.0, 6.18, 3.0, 0.35, [(f'**{a}**  ', b2)], 10.5, False, MUTED)
chips(s, [('A4 Why these tools', 'a4'), ('A5 All 25 workflows', 'a5')])

# 7 ONE ORDER
s = base('story', '03 · SOLUTION', 'One real order, start to finish: 80 pieces, ₹42,100',
         'Distributor C01 orders 50 trays and 30 key holders. We ran it through the live system; each step is one module.', 'SOLUTION',
         '5:00-6:30. Tell it as a story: order arrives, honest date, late supplier switched, timber with a passport, artisans report and supervisor approves, owner sees it all, buyer pays. Then hand over to the demo.')
steps = [('Order checked', 'Shortage found; safe date 12 Dec; owner confirms in one tap', 'M1 · R1 R5'),
         ('Supplier switched', 'S01 confirms late; backup S02 offered; owner taps Switch', 'M2 · R2'),
         ('Timber passport', 'Moisture 10.5% accepted; lot gets origin, GPS, transit pass', 'M4 · R3'),
         ('Floor reports', 'Artisan taps 25 done; supervisor approves; ERPNext posts', 'M3 · R4'),
         ('Owner sees all', 'Dashboard, 09:00 digest, asks the AI in Hindi', 'M6 · R5'),
         ('Buyer pays', 'Reminders day 15/45; ₹41,420 received', 'M5 · R5')]
box(s, 0.95, 2.18, 11.6, 0.03, LINE)
for i, (h, d, tag) in enumerate(steps):
    x = 0.45 + i * 2.08
    circle(s, x + 0.25, 1.85, 0.66, WOOD if i < 5 else GOOD, str(i + 1), 16)
    text(s, x, 2.6, 2.0, 0.35, h, 13, True, INK, font=HF)
    text(s, x, 2.95, 1.98, 0.85, d, 10, False, MUTED)
    text(s, x, 3.78, 2.0, 0.3, tag, 9, True, WOOD2)
shots = [('erpnext/erp_02_sales_order_section.png', 'ERPNext order: check result, suggested date, owner decision'),
         ('report_crops/tg_artisan_supervisor.png', 'Telegram: artisan reports, supervisor approves'),
         ('erpnext/erp_05_batch_passport_section.png', 'ERPNext lot passport for the timber batch')]
xs = [(0.45, 4.6), (5.2, 2.9), (8.25, 4.6)]
for (p, cap), (x, w) in zip(shots, xs):
    picture(s, IMG(p), x, 4.2, w, 2.05)
    text(s, x, 6.27, w, 0.3, cap, 8.5, False, MUTED, 'c', italic=True)
chips(s, [('A6 ERPNext evidence', 'a6')])

# 8 DEMO
s = base('demo', '04 · LIVE DEMO', 'Live demo: four minutes on the real system',
         'Same order flow, on screen. If the network fails, the 3:50 recorded video plays instead.', 'DEMO',
         '6:30-10:30. Run demo_prep.py the day before. Order: 1 distributor sends order in the demo app, 2 owner confirms on Telegram, 3 artisan reports and supervisor approves, 4 owner dashboard and cash forecast, 5 ask the AI a question in Hindi. Leave 20 s between AI questions.')
demo = [('Send an order', 'Distributor screen in the demo app', 'shivalik-demo-app.vercel.app'),
        ('Owner confirms the date', 'Telegram: check result, one tap', '@bdtgrp_bot'),
        ('Artisan reports, supervisor approves', 'Hindi buttons; ERPNext job card updates', 'Telegram + ERPNext'),
        ('Owner view', 'Dashboard, money to collect, 13-week cash', 'signed web pages'),
        ('Ask the AI', '“Aaj kaunse orders late hain?”', 'Gemini, read-only')]
for i, (h, d, t) in enumerate(demo):
    y = 1.9 + i * 0.93
    circle(s, 0.5, y + 0.08, 0.6, WOOD, str(i + 1), 15)
    text(s, 1.3, y, 4.6, 0.38, h, 14, True, INK, font=HF)
    text(s, 1.3, y + 0.38, 4.6, 0.35, d, 11, False, MUTED)
    text(s, 5.2, y + 0.1, 2.0, 0.35, t, 9, True, WOOD2, 'r')
picture(s, IMG('tg_pairs/p01_menu_dashboard.png'), 7.5, 1.8, 2.6, 4.65)
picture(s, IMG('tg_pairs/p12_ai.png'), 10.25, 1.8, 2.6, 4.65)
chips(s, [('A10 Telegram tour', 'a10')])

# 9 STAKEHOLDERS
s = base('people', '04 · ADOPTION', 'It works only if every stakeholder gains, so each hurdle has a fix',
         'Adoption, not software, decides the return. We designed for the least digital user first.', 'DEMO',
         '10:30-11:15. Pick three: artisans (Hindi, voice, transparent pay), suppliers (no login), EU buyer (EUDR from 30 Dec 2026 / 30 Jun 2027). Regulation detail in A7.')
sh = [('Owner', 'No time; distrusts systems', 'One tap; system only suggests'), ('Supervisor', 'Extra work, blamed for counts', 'Approve buttons; named champion'),
      ('Artisans', 'Low literacy; pay disputes', 'Hindi buttons, voice; approved = paid'), ('Accountant', 'Retyping, chasing payments', 'Invoice from dispatch; reminders ready'),
      ('Suppliers', 'Won’t install apps', 'One signed link, no login'), ('Distributor', 'Unreliable dates', 'Dates only after a check; status link'),
      ('EU buyer', 'Needs legal-origin proof (EUDR)', 'Lot passport + EUDR data pack'), ('Regulators', 'MSMED 45 days, DPDP, wages', 'Interest statements, minimal data')]
for i, (w, h, f) in enumerate(sh):
    x, y = 0.45 + (i % 4) * 3.13, 1.9 + (i // 4) * 2.3
    card(s, x, y, 3.0, 2.1, accent=WOOD)
    text(s, x + 0.2, y + 0.2, 2.6, 0.4, w, 15, True, INK, font=HF)
    text(s, x + 0.2, y + 0.65, 2.65, 0.6, h, 10.5, False, MUTED)
    box(s, x + 0.2, y + 1.25, 2.6, 0.01, LINE)
    text(s, x + 0.2, y + 1.32, 2.65, 0.7, ('✓ ', f), 11.5, True, GOOD)
chips(s, [('A7 Regulation', 'a7')])

# 10 VALUE
s = base('value', '05 · VALUE', 'Pays back in 4.3 months; only slow adoption loses money',
         'Three-year view at 12%, benefits ramped 60% / 90% / 100%. All figures in ₹ lakh.', 'VALUE',
         '11:15-12:15. Lead with payback. Then honesty: the conservative case is negative only if adoption is slow AND running costs are high. That is why the roadmap has a champion and an adoption watch.')
big = [('7.29', 'benefit a year at full use'), ('1.28', 'one-time cost'), ('0.83', 'running cost a year'), ('11.06', '3-year NPV (base)')]
for i, (n, l) in enumerate(big):
    y = 1.85 + i * 1.12
    card(s, 0.45, y, 2.9, 1.0, INK if i == 3 else CARD, None if i == 3 else LINE)
    text(s, 0.65, y + 0.08, 2.6, 0.55, ('₹' + n + ' L'), 24, True, 'F3C98B' if i == 3 else WOOD, font=HF)
    text(s, 0.65, y + 0.6, 2.6, 0.35, l, 10.5, False, 'FFFFFF' if i == 3 else MUTED)
cd = CategoryChartData(); cd.categories = ['Conservative', 'Base', 'Optimistic']; cd.add_series('NPV', (-1.70, 11.06, 23.51))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(3.6), Inches(2.15), Inches(4.4), Inches(4.25), cd); ch = gf.chart
text(s, 3.6, 1.82, 4.4, 0.3, '3-YEAR NPV BY SCENARIO (₹ LAKH)', 10, True, WOOD)
ch.has_title = False; ch.has_legend = False; pl = ch.plots[0]; pl.gap_width = 70; pl.has_data_labels = True
pl.data_labels.font.size = Pt(12); pl.data_labels.font.bold = True; pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
for idx, col in enumerate([BAD, WOOD, GOOD]):
    pt = pl.series[0].points[idx]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(col)
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW; ch.category_axis.tick_labels.font.size = Pt(10.5); ch.category_axis.format.line.color.rgb = rgb(LINE)
ch.font.name = BF
cd2 = CategoryChartData()
ben = [('Piece-count disputes', 0.09), ('Artisan idle time', 0.21), ('Emergency buying', 0.22), ('Faster collection', 0.89), ('Re-quoting on cost rises', 0.90),
       ('Less timber wastage', 0.94), ('Fewer late deductions', 1.03), ('Owner time freed', 1.50), ('Distributor volume kept', 1.51)]
cd2.categories = [b[0] for b in ben]; cd2.add_series('₹ lakh', [b[1] for b in ben])
text(s, 8.3, 1.82, 4.6, 0.3, 'WHERE THE ₹7.29 LAKH COMES FROM', 10, True, WOOD)
gf2 = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(8.25), Inches(2.1), Inches(4.65), Inches(4.35), cd2); c2 = gf2.chart
c2.has_title = False; c2.has_legend = False; p2 = c2.plots[0]; p2.gap_width = 45; p2.has_data_labels = True
p2.data_labels.font.size = Pt(9); p2.data_labels.number_format = '0.00'; p2.data_labels.number_format_is_linked = False
p2.series[0].format.fill.solid(); p2.series[0].format.fill.fore_color.rgb = rgb(WOOD2)
c2.value_axis.visible = False; c2.value_axis.has_major_gridlines = False
c2.category_axis.tick_labels.font.size = Pt(9.5); c2.category_axis.format.line.color.rgb = rgb(LINE); c2.font.name = BF
chips(s, [('A8 Cost-benefit detail', 'a8')])

# 11 PLAN
s = base('plan', '06 · PLAN', 'Roll out in 20 weeks: rules, then records, then automation',
         'Each phase has an exit test. The prototype already beats most targets.', 'PLAN',
         '12:15-13:00. Gantt left, results right. Stress the exit tests and the champion. Risks and test log are in A9.')
ph = [('0 Rules', 0, 2, 'R1-R6 signed, champion named'), ('1 Records', 2, 6, 'Items, BOMs, opening stock'), ('2 Orders + buying', 6, 9, 'Modules 1-2'),
      ('3 Shop floor', 9, 13, 'Module 3, Power Apps'), ('4 Money', 13, 16, 'Module 5'), ('5 Export', 16, 20, 'EUDR pack, e-invoice'), ('6 Sustain', 20, 22, 'Monthly scorecard')]
gx, gw = 2.35, 4.95
text(s, 0.45, 1.85, 6.9, 0.3, 'PHASES (WEEKS)', 10, True, WOOD)
for wk in range(0, 21, 4):
    text(s, gx + gw * wk / 22 - 0.2, 2.15, 0.4, 0.25, str(wk), 8.5, False, MUTED, 'c')
    box(s, gx + gw * wk / 22, 2.42, 0.005, 4.0, LINE)
for i, (n, a, b, d) in enumerate(ph):
    y = 2.5 + i * 0.56
    text(s, 0.45, y, 1.9, 0.45, n, 11, True, INK, anchor='m')
    bb = box(s, gx + gw * a / 22, y + 0.06, gw * (b - a) / 22, 0.34, GOOD if i == 6 else WOOD, None, MSO_SHAPE.ROUNDED_RECTANGLE); bb.adjustments[0] = 0.3
    text(s, gx + gw * b / 22 + 0.05, y, 2.4, 0.45, d, 8.5, False, MUTED, anchor='m') if b < 17 else text(s, gx + gw * a / 22 - 2.45, y, 2.4, 0.45, d, 8.5, False, MUTED, 'r', anchor='m')
text(s, 7.75, 1.85, 5, 0.3, 'KPIS: BEFORE → TARGET → PROTOTYPE', 10, True, WOOD)
table(s, 7.75, 2.2, 5.15, [['KPI', 'Before', 'Target', 'Prototype'],
      ['Time to confirm a date', '1–2 days', 'Same day', '1 min'], ['Orders dated after a check', '0%', '100%', '100%'],
      ['Supplier dates in writing', '0%', '100%', '100%'], ['Report → approval', 'End of day', '< 4 h', '17 min'],
      ['Timber lots traceable', '0%', '100%', '100%'], ['Debtor days', '60', '45', 'Reminders live'],
      ['On time in full', '57.7%', '85%', 'After go-live']], [2.3, 1.0, 1.0, 1.1], 10, rowh=0.5, bold_first=True)
chips(s, [('A9 Risks and tests', 'a9')])

# 12 CLOSE
s = base('close', '07 · RECOMMENDATION', 'Start with the rules, and name a champion',
         'A 14-person workshop does not need a big ERP project. It needs clear rules, one record, and automation where hand-offs fail.', None,
         '13:00-13:30. Five recommendations, thank the panel, invite questions. Appendix is linked for Q&A.')
recs = [('Roll out in roadmap order', 'rules → records → automation'), ('Make the supervisor the champion', 'review the scorecard monthly for 6 months'),
        ('Keep artisans on Telegram', 'Power Apps only where Microsoft 365 is already paid'), ('Prepare EUDR lot data now', 'with the exporter, before 30 Jun 2027'),
        ('Move to paid hosting and AI key', 'about ₹600 a month for n8n before real use')]
for i, (h, d) in enumerate(recs):
    y = 1.9 + i * 0.9
    circle(s, 0.5, y + 0.05, 0.6, WOOD, str(i + 1), 15)
    text(s, 1.3, y, 6.0, 0.4, h, 15, True, INK, font=HF)
    text(s, 1.3, y + 0.4, 6.0, 0.35, d, 11, False, MUTED)
card(s, 7.75, 1.85, 5.15, 4.55, INK, None)
text(s, 8.05, 2.05, 4.6, 0.6, 'Thank you', 30, True, 'FFFFFF', font=HF)
team = ['Dhruvin Dungrani · C005', 'Nishant Singhal · C017', 'Danish Ur Rahman · C033', 'Abhinav Davangeri · C048', 'Nikhita Suresh · C057', 'Yuvika Baid · C061']
for i, t in enumerate(team):
    text(s, 8.05 + (i % 2) * 2.4, 2.85 + (i // 2) * 0.45, 2.4, 0.4, t, 10.5, False, 'F3E3D2')
box(s, 8.05, 4.35, 4.55, 0.01, WOOD2)
text(s, 8.05, 4.45, 4.6, 1.8, ['**Try it**', 'Demo app: shivalik-demo-app.vercel.app', 'Telegram: @bdtgrp_bot', 'Code + docs: github.com/Dhruvin2801/BDT'], 10.5, False, 'FFFFFF', spacing=3)
chips(s, [('A11 Links and demo setup', 'a11')])

# 13 APPENDIX INDEX
s = base('appx', 'APPENDIX', 'Appendix: the detail behind the deck',
         'For Q&A. Every page links back to the slide it supports.', 'APPENDIX')
AX = [('A1', 'Research before design', 'a1'), ('A2', 'Process map: before and after', 'a2'), ('A3', 'Institutional voids', 'a3'),
      ('A4', 'Why these tools (scored)', 'a4'), ('A5', 'All 25 n8n workflows', 'a5'), ('A6', 'ERPNext evidence', 'a6'),
      ('A7', 'Regulation, now and coming', 'a7'), ('A8', 'Cost-benefit detail', 'a8'), ('A9', 'Risks and test results', 'a9'),
      ('A10', 'Telegram tour', 'a10'), ('A11', 'Links and demo setup', 'a11')]
for i, (c, t, k) in enumerate(AX):
    x, y = 0.45 + (i % 4) * 3.13, 1.9 + (i // 4) * 1.45
    b = card(s, x, y, 3.0, 1.25)
    text(s, x + 0.2, y + 0.15, 1, 0.5, c, 22, True, WOOD, font=HF)
    text(s, x + 0.2, y + 0.68, 2.7, 0.5, t, 12, True, INK)
    LINKS.append((b, k))
b = box(s, 0.45 + 3 * 3.13, 1.9 + 2 * 1.45, 3.0, 1.25, WOOD, None, MSO_SHAPE.ROUNDED_RECTANGLE); b.adjustments[0] = 0.06
text(s, 0, 0, 0, 0, '◂ Back to the deck', 14, True, 'FFFFFF', 'c', anchor='m', shape=b); LINKS.append((b, 'exec'))

# A1
s = appx('a1', 'A1', 'Research before design', 'Two rounds of desk research, done before choosing any tool.', 'problem')
table(s, 0.45, 1.9, 12.45, [['Round', 'Sources', 'What we learned'],
      ['1 · India and Saharanpur', 'MoSPI, NITI Aayog, D&B MSME surveys; craft-economy studies; Saharanpur cluster studies', 'Units are informal and owner-run; middlemen control orders and timber; few know about certification; ERP fails when process is not fixed first'],
      ['2 · Global small manufacturers', 'Make-to-order firms in Germany, Japan, China, Vietnam, Italy, US; World Bank, OECD, MIT, Gartner', 'Top pains: late payment, input inflation, owner overload, traceability. Use fell 80% → 35% without a champion (World Bank)'],
      ['What NOT to automate', 'Failed or low-return technology at this size', 'RPA where APIs exist, blockchain traceability, ML forecasts without clean history, autonomous AI agents']],
      [2.2, 4.3, 6], 11, rowh=0.85, bold_first=True)
facts = [('₹8,525 cr', 'wood share of ₹33,123 cr handicraft exports'), ('₹7.34 L cr', 'delayed payments owed to MSMEs'), ('127 days', 'cash cycle of micro firms'), ('+20–30%', 'Saharanpur input costs in 2026')]
for i, (n, l) in enumerate(facts):
    x = 0.45 + i * 3.13; card(s, x, 5.25, 3.0, 1.2)
    text(s, x + 0.2, 5.33, 2.7, 0.5, n, 20, True, WOOD, font=HF); text(s, x + 0.2, 5.85, 2.7, 0.45, l, 10.5, False, MUTED)

# A2
s = appx('a2', 'A2', 'Order to cash, before and after', 'Process audit using BPM concepts (Kelkar).', 'problem')
picture(s, IMG('diagrams/asis_tobe.png'), 0.45, 1.75, 12.45, 4.75, border=False)

# A3
s = appx('a3', 'A3', 'Institutional voids, and how we fill them', 'The institutions a large firm relies on are missing for a micro unit.', 'chain')
table(s, 0.45, 1.85, 12.45, [['Institutional void', 'Effect on Shivalik', 'How the solution fills it'],
      ['No enforceable supplier commitments', 'Late timber discovered too late', 'Signed confirmation link; reliability tracked per supplier (R2)'],
      ['Weak payment enforcement, buyer power', '60 debtor days, cash gaps', 'Reminders day 15/45; statements with MSMED Act interest'],
      ['No affordable origin certification', 'Cannot prove legal timber to EU buyers', 'Lot passport, QR labels, EUDR data pack (R3)'],
      ['Middlemen hold market information', 'Weak bargaining, quotes on old prices', 'Status link; cost-rise alert; profit per order'],
      ['No formal labour records, low digital literacy', 'Pay disputes, artisans leave', 'Approved counts → piece-rate sheet; Hindi buttons, voice'],
      ['No IT staff or support market', 'Systems fade after training', 'Cloud tools, no servers; named champion; adoption watch']],
      [3.6, 3.3, 5.5], 11, rowh=0.62, bold_first=True)

# A4
s = appx('a4', 'A4', 'Why these tools', 'Weighted scores: cost 30%, fit 25%, integration 20%, ease 15%, scale 10%.', 'arch')
table(s, 0.45, 1.85, 12.45, [['Layer', 'Chosen', 'Score', 'Alternatives scored', 'Why'],
      ['System of record', 'ERPNext v16', '4.60', 'Odoo 3.85 · Tally 3.05 · SAP B1 2.90', 'Open source, priced per site, full manufacturing'],
      ['Integration', 'n8n on Render', '4.70', 'Make 3.55 · Power Automate 3.15 · Zapier 2.85', 'Code in flows, no per-run fee'],
      ['Staff channel', 'Telegram bot', '4.60', 'WhatsApp API 3.25', 'Free, no install, Hindi buttons'],
      ['Microsoft channel', 'Power Apps + SharePoint', '–', '–', 'Microsoft sign-in; SharePoint logs every submission'],
      ['Scheduler', 'Make.com', '–', '–', 'Second platform for the 09:00 digest; free tier'],
      ['AI assistant', 'Google Gemini', '–', '–', 'Hindi/English and voice; read-only over live data'],
      ['Not used', 'RPA, blockchain', '–', '–', 'APIs exist; a lot passport gives the same trust']],
      [2.0, 2.2, 0.8, 3.8, 3.7], 11, rowh=0.55, bold_first=True)

# A5
s = appx('a5', 'A5', 'Six modules, 25 small n8n workflows', 'Each web page or scheduled check is its own workflow; most have 2–3 steps.', 'arch')
table(s, 0.45, 1.85, 5.6, [['Module', 'Workflows'], ['1 Order promise', 'Order intake · order status'], ['2 Supplier', 'Send links · supplier page · submit'],
      ['3 Shop floor', 'Telegram router (+AI) · 3 Power Apps bridges'], ['4 Traceability', 'Dispatch links/page · passport · QR labels · EUDR'],
      ['5 Money', 'Reminders · statement · cost alert · profit · cash · wages'], ['6 Owner view', 'Digest · dashboard · scorecard · adoption watch'],
      ['Technical', 'Keep server awake']], [1.6, 4], 10, rowh=0.55, bold_first=True)
picture(s, IMG('n8n_full/_workflow_list.png'), 6.3, 1.85, 6.6, 4.6)

# A6
s = appx('a6', 'A6', 'ERPNext evidence from the demo order', 'Screens from the live system after the order ran end to end.', 'story')
ev = [('erpnext/erp_08_purchase_order_section.png', 'Purchase order to backup S02, with the owner’s reason'),
      ('erpnext/erp_16_quality_inspection_section.png', 'Moisture inspection on receipt: 10.5%, accepted'),
      ('erpnext/erp_06_job_card_section.png', 'Job card time logs, posted only after approval'),
      ('erpnext/erp_23_sales_invoice_paid.png', 'Sales invoice paid: ₹41,420')]
for i, (p, c) in enumerate(ev):
    x, y = 0.45 + (i % 2) * 6.3, 1.75 + (i // 2) * 2.45
    picture(s, IMG(p), x, y, 6.15, 2.1); text(s, x, y + 2.1, 6.15, 0.3, c, 9, False, MUTED, 'c', italic=True)

# A7
s = appx('a7', 'A7', 'Regulation, now and coming', 'Rules that are changing, and what the system already does about them.', 'people')
table(s, 0.45, 1.85, 12.45, [['Regulation', 'Requirement', 'How it is changing', 'Our response'],
      ['EU Deforestation Regulation 2023/1115 (amended 2025/2650)', 'Proof of legal, deforestation-free wood with plot GPS', 'Large operators 30 Dec 2026, small 30 Jun 2027', 'Lot passport with GPS; EUDR pack (CSV + GeoJSON)'],
      ['MSMED Act s.15–16; Income Tax 43B(h)', 'Pay within 45 days or owe interest', 'Late payments not tax-deductible for buyer', 'Day 15/45 reminders; interest on statements'],
      ['GST e-invoicing', 'E-invoice above ₹5 crore turnover', 'Threshold keeps falling', 'India Compliance app installed'],
      ['DPDP Act 2023, Rules 2025', 'Consent and purpose limits', 'Phased in over 18 months from Nov 2025', 'Minimal staff data; written notice'],
      ['Code on Wages 2019', 'Piece rates ≥ minimum wage', 'In force since Nov 2025', 'Piece-rate sheet to check earnings'],
      ['UP timber transit rules', 'Transit pass per lot', 'Paper-based today', 'Pass number stored on each lot']],
      [3.2, 3.0, 3.0, 3.3], 10.5, rowh=0.62, bold_first=True)

# A8
s = appx('a8', 'A8', 'Cost-benefit detail', 'Three scenarios, 3 years, 12% discount rate. ₹ lakh.', 'value')
table(s, 0.45, 1.85, 6.1, [['Result', 'Conservative', 'Base', 'Optimistic'],
      ['Benefit / year (full use)', '4.14', '7.29', '11.42'], ['One-time cost', '2.11', '1.28', '0.74'],
      ['NPV, 3 years', '−1.70', '11.06', '23.51'], ['Payback', '> 36 mo', '4.3 mo', '< 4 mo'],
      ['Adoption ramp', '40/70/80%', '60/90/100%', '80/100/100%'],
      ['Debtor days after', '52', '45', '40'], ['On time in full after', '75%', '85%', '90%']],
      [2.4, 1.3, 1.1, 1.3], 10.5, rowh=0.52, bold_first=True)
picture(s, IMG('charts/cumulative.png'), 6.8, 1.85, 6.1, 3.3)
text(s, 6.8, 5.3, 6.1, 1.0, 'Costs include an implementation partner, devices, hosting and support. Conservative loses money only when adoption is slow **and** running costs are high.', 11, False, MUTED)

# A9
s = appx('a9', 'A9', 'Risks, and how we tested', 'Main risks with their mitigations; tests run on the live prototype.', 'plan')
table(s, 0.45, 1.85, 6.1, [['Risk', 'Mitigation'], ['Use fades after month one', 'Champion, adoption watch, pay tied to approved reports'],
      ['Wrong BOM yields', 'Yield study; profit-per-order flags gaps > 10%'], ['Free hosting sleeps', 'Paid server before go-live'],
      ['AI gives a wrong answer', 'Read-only; numbers trace to ERPNext; people decide']], [2.2, 3.9], 10.5, rowh=0.75, bold_first=True)
table(s, 6.8, 1.85, 6.1, [['Test', 'Result'], ['Demo order end to end, from clean reset', '23/23 pass'],
      ['Order intake: bad key, bad data, repeats, status', '6/6'], ['Owner confirms on Telegram; supplier switched', 'Pass'],
      ['Make.com 09:00 digest', 'Pass'], ['Nine live web pages', '9/9 pass'], ['AI: 5 questions across 3 roles', 'All match ERPNext']],
      [4.3, 1.8], 10.5, rowh=0.55, bold_first=True)

# A10
s = appx('a10', 'A10', 'Telegram tour', 'Real screenshots of the bot for each role.', 'demo')
for i, p in enumerate(['tg_pairs/p04_artisan.png', 'tg_pairs/p05_supervisor.png', 'tg_pairs/p08_dues_cash.png', 'tg_pairs/p10_eudr_usage.png']):
    picture(s, IMG(p), 0.45 + i * 3.13, 1.8, 3.0, 4.65)

# A11
s = appx('a11', 'A11', 'Links and demo setup', 'Everything needed to rerun the demo. No passwords in this deck.', 'close')
table(s, 0.45, 1.85, 12.45, [['What', 'Where'],
      ['Demo app (distributor, artisan, office screens)', 'shivalik-demo-app.vercel.app'],
      ['Telegram bot (owner, supervisor, artisan roles)', '@bdtgrp_bot'],
      ['ERPNext (system of record)', 'bdt-grp-project.m.frappe.cloud'],
      ['n8n (25 workflows)', 'shivalik-n8n.onrender.com'],
      ['Code, workflows, tests, research, videos', 'github.com/Dhruvin2801/BDT'],
      ['Day before class', 'Run scripts/demo_prep.py (or GitHub Action “Prepare class demo”), then rehearse with docs/DEMO_RUNBOOK.md'],
      ['Backup if network fails', 'Shivalik_Demo_Video.mp4 (3:50) and Shivalik_Full_Walkthrough.mp4 (10:54)']],
      [4.5, 7.9], 11, rowh=0.55, bold_first=True)

# ---------- resolve links ----------
for shp, key in LINKS:
    shp.click_action.target_slide = SL[key]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides', len(LINKS), 'links')
