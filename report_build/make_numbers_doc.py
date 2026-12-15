"""Builds docs/Shivalik_Every_Number_Explained.docx: every number, its source and its calculation, in plain words.
Run: python report_build/make_numbers_doc.py   (then convert to PDF with Word)
"""
import pathlib
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "Shivalik_Every_Number_Explained.docx"
TEAL, ORANGE, GREY = RGBColor(0x12, 0x4A, 0x4D), RGBColor(0xD9, 0x82, 0x2B), RGBColor(0x55, 0x55, 0x55)

d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")


def shade(cell, hexcol):
    tc = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tc.append(sh)


def H(text, lvl=1):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True
    r.font.size = Pt(15 if lvl == 1 else 12); r.font.color.rgb = TEAL if lvl == 1 else ORANGE
    p.paragraph_format.space_before = Pt(12 if lvl == 1 else 8); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True


def P(text, bold=False, italic=False, color=None):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    parts = text.split("**")
    for i, t in enumerate(parts):
        r = p.add_run(t); r.bold = bold or i % 2 == 1; r.italic = italic
        if color: r.font.color.rgb = color
    return p


def B(text):
    p = P(text); p.style = d.styles["List Bullet"]; return p


def T(head, rows, widths=None, total=False):
    t = d.add_table(rows=1, cols=len(head)); t.style = "Table Grid"
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255); r.font.size = Pt(9.5); shade(c, "124A4D")
    for j, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; last = total and j == len(rows) - 1
            for k, s in enumerate(str(v).split("**")):
                r = cells[i].paragraphs[0].add_run(s); r.font.size = Pt(9.5); r.bold = last or k % 2 == 1
            if last: shade(cells[i], "FBEBD9")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def BOX(title, text):
    t = d.add_table(rows=1, cols=1); t.style = "Table Grid"; c = t.rows[0].cells[0]; shade(c, "E8F1F1")
    c.text = ""; r = c.paragraphs[0].add_run(title); r.bold = True; r.font.color.rgb = TEAL
    p = c.add_paragraph(); parts = text.split("**")
    for i, s in enumerate(parts):
        rr = p.add_run(s); rr.bold = i % 2 == 1
    d.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------- cover ----------------
p = d.add_paragraph(); r = p.add_run("SHIVALIK WOODCRAFT WORKS · BDT GROUP 4 · DIVISION C"); r.font.size = Pt(9); r.font.color.rgb = GREY; r.bold = True
p = d.add_paragraph(); r = p.add_run("Every number, where it comes from,\nand how we calculated it"); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = TEAL
P("A short, plain guide for the presentation and viva. Every rupee figure below can be recomputed live by running "
  "**python scripts/numbers_check.py** (in our GitHub repo). It needs no libraries and prints every calculation step by step.", color=GREY)

BOX("The one sentence to say if the professor asks “Is this real data?”",
    "“Shivalik is a **hypothetical** company. We built the scenario ourselves and **anchored every input to published research**: "
    "wages, margins, laws, prices and adoption studies. We then **simulated a year of orders** to measure a baseline, built a "
    "**working system** on real ERPNext and n8n, and **measured the proof numbers live**. Every number is labelled with its source, and "
    "every calculation can be re-run. In a real rollout, step one is to replace our assumptions with the firm’s own records; the formulas stay the same.”")

BOX("Never say", "✗ “This is a real company” · ✗ “The data is real” · ✗ “We interviewed the owner” (unless one of us really did). "
    "Be open about it: the topic is about how to digitise, and a transparent, re-runnable model is a strength.")

# ---------------- 1 ----------------
H("1. Our numbers come in five kinds")
P("Every number in the report and deck has one of these five labels. If you know which kind a number is, you can answer any “where did this come from?” question.")
T(["Label", "Kind", "What it means", "Examples"], [
    ["S", "Scenario assumption", "We set it when we designed the case (with AI help), choosing values typical of a small Saharanpur wood unit", "₹1.8 cr turnover, 14 people, 70% to one distributor, 60 debtor days, 3% late deduction, ₹500 owner hour"],
    ["R", "Published research", "Taken from a report, law, study or price list", "16% margin, ₹270/day wage, 45-day payment law, adoption 80%→35% without a champion"],
    ["M", "Simulated history", "Measured on 220 orders that our script generated from S + R", "57.7% on time, 31% shortages, S01 late 37%"],
    ["L", "Measured live", "Measured on our working ERPNext + n8n system", "1 min to confirm a date, 17 min to approve, 49 + 1 trays, 23/23 checks"],
    ["E", "Our estimate", "A judgement, always shown as low / base / high", "25% chance of keeping the distributor, 85% on-time target, 60/90/100% adoption"],
], [1.2, 3, 6, 6.8])

# ---------------- 2 ----------------
H("2. The scenario: what we assumed, and why it is reasonable")
T(["Assumption", "Value", "Label", "Why it is reasonable"], [
    ["Turnover", "₹1.8 crore a year", "S", "Micro enterprise (under ₹5 cr under MSME rules); typical for a 14-person craft unit"],
    ["People", "14 (owner, supervisor, accountant, 11 artisans)", "S", "UP MSME model report: small wood units run with 10–12 workers"],
    ["Main customer", "Distributor C01 = 70% of sales", "S", "Research: middlemen control orders in Saharanpur (Bansal 2014)"],
    ["Gross margin", "16%", "R", "UP MSME wood-unit project report: 15–17%"],
    ["Debtor days", "60 today → 45 target", "S → R", "Research: Indian micro firms wait ~75 days; MSMED Act limit is 45 days"],
    ["Cost of capital", "12% a year", "S", "Normal bank working-capital rate for an MSME"],
    ["Timber", "35% of turnover", "S", "Wood is the main input; our live demo order shows all materials ≈ 50%"],
    ["Late deduction", "3% of a late order", "S", "Common distributor penalty clause"],
    ["Volume at risk", "30% of distributor’s orders", "S", "The trigger in our story: the distributor threatens to move volume"],
    ["Owner time", "12 hours a week on calls; ₹500 an hour", "S", "Owner of a ₹1.8 cr firm; ₹500/h ≈ ₹50,000 a month drawings"],
    ["Artisan wage", "₹270 a day (≈ ₹35 an hour)", "R", "IHD & Crafts Council of India craft-economy study"],
    ["Emergency buying", "4 a month × ₹600 extra", "S", "Rush trips and premium supplier for short items"],
], [3, 4.2, 1.3, 8.5])

# ---------------- 3 ----------------
H("3. Cost of the problem today: ₹13.1 lakh a year")
P("This was our first estimate of what the current way of working costs. It is the **upper limit**: in the business case we claim only about **half** of it (₹7.29 lakh).")
T(["Line", "Calculation", "₹ lakh"], [
    ["Margin at risk if the distributor moves 30%", "180 × 70% × 30% × 16%", "6.05"],
    ["Owner time on calls and paperwork", "8 h × 50 weeks × ₹500", "2.00"],
    ["Timber waste (3 points)", "180 × 35% × 3%", "1.89"],
    ["Late-delivery deductions (45% late)", "180 × 70% × 45% × 3%", "1.70"],
    ["Interest on cash stuck with buyers", "180 × (60 − 45) ÷ 365 × 12%", "0.89"],
    ["Emergency buying", "4 a month × 12 × ₹600", "0.29"],
    ["Artisans idle waiting for material", "8 people × 2 h × 50 weeks × ₹35", "0.28"],
    ["Total", "", "13.10"],
], [7, 7.5, 2.5], total=True)

# ---------------- 4 ----------------
H("4. The benefits: ₹7.29 lakh a year (base case, full adoption)")
P("One formula per benefit, each tied to one feature and one KPI that can be checked after go-live.")
T(["Benefit", "Calculation", "₹ lakh", "Feature that delivers it"], [
    ["Distributor volume kept", "180 × 70% × 30% × 16% × **25%** chance", "1.51", "On-time dates, lot traceability"],
    ["Owner time freed", "6 h × 50 weeks × ₹500", "1.50", "09:00 digest, dashboard, bot"],
    ["Fewer late deductions", "180 × 70% × (85% − 57.7%) × 3%", "1.03", "Material check (R1), supplier alerts (R2)"],
    ["Less timber waste", "180 × 35% × 1.5%", "0.94", "Recipes (BOMs), lot tracking"],
    ["Re-quoting after cost rises", "180 × 50% × 2% × 50%", "0.90", "Cost alert, profit per order"],
    ["Faster collection (interest only)", "180 × (60 − 45) ÷ 365 × 12%", "0.89", "Day-15/45 reminders, statements"],
    ["Less emergency buying", "0.29 × 75%", "0.22", "Shortages known early"],
    ["Less idle time", "0.28 × 75%", "0.21", "Supplier dates confirmed early"],
    ["Fewer count disputes", "8.91 payroll × 1%  (11 × ₹270 × 300 days = 8.91)", "0.09", "Supervisor approval, wage sheet"],
    ["Total", "", "7.29", ""],
], [4.2, 6.3, 1.6, 4.9], total=True)
P("**Why it is half of ₹13.1 lakh:** we count only a 25% chance of keeping the distributor (1.51 instead of 6.05), "
  "half the waste cut (1.5 instead of 3 points), and a realistic on-time target (85%, not 100%).", italic=True)

# ---------------- 5 ----------------
H("5. The costs")
T(["One-time cost", "₹ lakh", "How we got it"], [
    ["Implementation partner", "0.80", "10 days × ₹8,000 (our workflows are already built)"],
    ["Staff time (data entry, yield study)", "0.06", "Supervisor 40 h × ₹75 + accountant 40 h × ₹62"],
    ["Training", "0.12", "14 staff × 2 half-days + trainer"],
    ["Devices", "0.30", "3 phones × ₹7,000 + label printer ₹6,000 + moisture meter ₹2,500 + buffer"],
    ["Total one-time", "1.28", ""],
], [6, 2, 9], total=True)
T(["Running cost a year", "₹ lakh", "How we got it"], [
    ["ERPNext hosting (Frappe Cloud)", "0.18", "₹1,500 a month (published plans ₹410–3,600)"],
    ["n8n hosting", "0.07", "≈ ₹600 a month small server"],
    ["Support contract", "0.48", "Partner about half a day a month"],
    ["Champion time", "0.075", "Supervisor 2 h a week × 50 × ₹75"],
    ["QR labels", "0.02", "Labels for timber lots"],
    ["Power Apps licences", "0.00", "Not in base case: Telegram is free (₹1,870 per user a month otherwise)"],
    ["Total running", "0.83", "(exact sum 0.825, shown as 0.83)"],
], [6, 2, 9], total=True)

# ---------------- 6 ----------------
H("6. NPV and payback, step by step")
P("Benefits start slowly because people take time to adopt a new system (World Bank study: use fell from 80% to 35% where no one championed it). "
  "So we count **60% in year 1, 90% in year 2, 100% in year 3**.")
T(["Year", "Net benefit = 7.29 × adoption − 0.83", "Today’s value at 12%"], [
    ["1", "7.29 × 60% − 0.83 = **3.55**", "3.55 ÷ 1.12 = 3.17"],
    ["2", "7.29 × 90% − 0.83 = **5.74**", "5.74 ÷ 1.12² = 4.58"],
    ["3", "7.29 × 100% − 0.83 = **6.47**", "6.47 ÷ 1.12³ = 4.61"],
    ["", "Less one-time cost", "− 1.28"],
    ["NPV", "", "≈ ₹11.06 lakh"],
], [2, 8, 7], total=True)
B("**Payback** = one-time cost ÷ monthly net benefit in year 1 = 1.28 ÷ (3.55 ÷ 12) = 1.28 ÷ 0.30 ≈ **4.3 months**.")
B("**Cash released once** = 180 × (60 − 45) ÷ 365 ≈ **₹7.4 lakh**. This is cash coming in sooner, **not profit**, so it is NOT added to the benefit. Only the interest on it (₹0.89 L) is.")

H("Three scenarios", 2)
T(["", "Conservative", "Base", "Optimistic"], [
    ["Benefit a year", "₹4.14 L", "₹7.29 L", "₹11.42 L"],
    ["One-time cost", "₹2.11 L", "₹1.28 L", "₹0.74 L"],
    ["Running cost a year", "₹2.39 L", "₹0.83 L", "₹0.47 L"],
    ["3-year NPV at 12%", "−₹1.70 L", "₹11.06 L", "₹23.51 L"],
    ["Payback", "over 3 years", "4.3 months", "≈ 1 month"],
], [5, 4, 4, 4])
P("**Why we show a case that loses money:** the conservative case assumes slow adoption (40% in year 1), a bigger support contract, "
  "top hosting and 3 Power Apps licences. It tells the owner that the real risk is **adoption, not software**, which is why we recommend naming a champion. "
  "Moving any single input to its worst value still leaves the base NPV positive (lowest ₹9.3 lakh).", italic=True)

# ---------------- 7 ----------------
H("7. The simulated 220-order history (our baseline)")
P("To measure a “before” picture with real counts instead of single guesses, our script generated **one year of history** "
  "(3 Nov 2025 – 1 Nov 2026): 220 sales orders, 1,330 order lines, 522 purchase orders and 3,744 job steps, using our 10 products, their recipes, "
  "6 suppliers and 8 workstations. Wages, timber and packaging prices were taken from real listings (UP minimum wage notification, IndiaMART, Moglix). "
  "The script is seeded (seed 20261119), so it produces exactly the same data every time.")
P("We **built five patterns in on purpose** to match the story: festive demand peaking in October (×1.55), finishing as the bottleneck, "
  "supplier S01 late about 4 times in 10, about a third of orders hitting a shortage, and the distributor paying slowly. "
  "So these results show **what our scenario produces**, not discoveries about a real firm. Say that openly.")
T(["Baseline KPI", "Count", "Result", "Used for"], [
    ["On time in full, all orders", "127 of 220", "57.7%", "Starting point for late deductions"],
    ["Orders delayed by a material shortage", "69 of 220", "31.4%", "Why rule R1 (check before promising)"],
    ["On time in full, festive Sep–Nov", "20 of 61", "32.8%", "Festive season is the worst"],
    ["Supplier S01 purchase orders late", "67 of 182", "36.8%", "Why rule R2 and a backup supplier"],
    ["Supplier S02 purchase orders late", "3 of 28", "10.7%", "Why S02 is the backup"],
    ["On time in full, distributor C01", "34 of 64", "53.1%", "Why the distributor is unhappy"],
], [5.5, 2.5, 2, 7])
P("The ranges in the report (e.g. 57.7%, 95% range 51–64%) are standard confidence intervals for a proportion (Wilson method) on these counts.", italic=True)

# ---------------- 8 ----------------
H("8. Measured live on our working system")
T(["Number", "What it is", "How it was measured"], [
    ["1 minute", "Order arrives → owner confirms a date (was 1–2 days)", "ERPNext timestamps on the demo order"],
    ["17 minutes", "Artisan report → supervisor approval (was end of day)", "Average of job-card timestamps"],
    ["49 + 1", "50 trays: 49 passed, 1 rejected for a finish crack", "ERPNext quality inspection and stock"],
    ["100%", "Timber lots traceable", "Lot passport on every batch"],
    ["23 / 23", "Automated checks passed in a full end-to-end run", "Our test script; log in the repo"],
    ["49.6%", "Materials share of the demo order", "₹20,895 materials ÷ ₹42,100 order value"],
    ["25", "Live n8n workflows, in 6 modules", "n8n workflow list"],
], [2.5, 7.5, 7])

# ---------------- 9 ----------------
H("9. Questions a sharp professor could ask, and the honest answers")
T(["Question", "Answer"], [
    ["“Is the company real?”", "No. It is a hypothetical case we designed to be typical of Saharanpur wood units, anchored to published research. The system is real and working."],
    ["“Who made up the numbers?”", "We set the scenario with AI help (declared in our AI-usage report), then checked each input against a source: wage study, MSME project report, MSMED Act, price listings. Each one is labelled S, R, M, L or E."],
    ["“₹13.1 L uses 45% late, but your baseline says 57.7% on time (42.3% late). Why?”", "₹13.1 L was our first rough estimate, made before the simulation. The business case uses the measured 57.7%. The difference is ₹0.1 lakh."],
    ["“Your 220 simulated orders add up to only ₹1.03 crore, not ₹1.8 crore.”", "The simulation covers our 10 modelled products and was used to measure **rates** (on-time %, shortage %, supplier lateness), not rupee totals. All rupee figures use the ₹1.8 crore scenario turnover. Fixing this means scaling the order volume; the rates would not change."],
    ["“The simulation says 75.7% to the distributor and 57 debtor days, not 70% and 60.”", "Random variation in the simulated year; it is close to the scenario. We kept the round scenario values for the business case to stay conservative."],
    ["“Why 25% chance of keeping the distributor?”", "On-time delivery is necessary but not enough to keep a buyer, so we count only a quarter of that value. It is the input that moves NPV most; even at 10% the NPV is ₹9.3 lakh."],
    ["“Where does 85% on-time come from?”", "Our target, between published job-shop results (75% → 93%). The conservative case uses 75%."],
    ["“Why should we trust a simulation?”", "It does not prove the benefit; it shows the method. The method (one formula per benefit, KPI on a live scorecard, three scenarios, sensitivity) is what a real rollout would use on real records."],
    ["“How do I check your maths?”", "Run python scripts/numbers_check.py. Every line is printed; change any input and it recalculates."],
], [6, 11])

# ---------------- 10 ----------------
H("10. Research behind the inputs")
T(["Source", "What we took from it"], [
    ["IHD & Crafts Council of India (2026), economics of Indian crafts", "Artisan wage ≈ ₹270 a day"],
    ["UP MSME wooden-furniture model project report", "Gross margin 15–17%; small unit size and machinery"],
    ["UP minimum wage notification, 1 Oct 2026 (Zone II)", "Skilled ₹16,251 a month; labour cost in the recipes"],
    ["MSMED Act 2006 s.15–16; Income Tax Act s.43B(h)", "45-day payment limit, interest on late payment"],
    ["World Bank (2023), SME digital adoption study", "Use fell 80% → 35% without a champion → adoption ramp"],
    ["Christofi et al. (2013)", "ERP fails without fixing the process first → our six rules"],
    ["D&B / UGRO MSME Sampark report", "Micro-firm cash cycle ≈ 127 days"],
    ["GAME-FISME-C2FO (2024)", "₹7.34 lakh crore of MSME payments stuck"],
    ["EPCH export statistics 2024-25", "Wood handicraft exports ₹8,525 cr of ₹33,123 cr"],
    ["ETV Bharat (2026)", "Saharanpur input costs up 20–30%"],
    ["EU Regulation 2023/1115 (EUDR)", "Timber-origin proof → lot passport"],
    ["IndiaMART, Moglix, Parul Packaging listings (Nov 2026)", "Timber, finish and carton prices"],
    ["Frappe Cloud, n8n, Microsoft, Telegram price pages", "Hosting and licence costs"],
], [8, 9])

# ---------------- 11 ----------------
H("11. How we built the scenario: research, a conversation, then a model")
P("Say it in this order:")
B("**Secondary research first.** IHD & Crafts Council of India (₹270/day wage), UP MSME wood-unit project report (16% margin), "
  "EPCH export statistics, D&B/UGRO MSME Sampark report (127-day cash cycle), World Bank SME adoption study, Christofi et al. 2013 "
  "(fix the process before the ERP), Bansal 2014 (middlemen in Saharanpur), MSMED Act (45-day limit), EU deforestation regulation, ETV Bharat 2026 (input costs +20–30%).")
B("**An informal conversation for the basic idea.** A relative who runs a small wood/furniture unit (fill in: who, where) explained how the business "
  "really works: orders come through a middleman, timber supply is unreliable, payments come late, counts are kept in notebooks. "
  "**He gave us the picture, not the numbers.** The numbers we set from research.")
B("**Then the scenario and the simulation.** We designed Shivalik as a typical unit, then simulated a year of its orders to measure each problem with counts.")
BOX("Careful", "Only mention the relative if it really happened, and be ready to say who and what they told you. Do not credit them with any number (70%, 60 days, etc.). "
    "The report does not mention this conversation, so call it “an informal conversation to understand the business”, not an interview.")

H("How the simulation works", 2)
T(["Part", "What went in"], [
    ["Products", "10 products, each with a recipe (boards, handles, finish, cartons) and 7–8 production steps"],
    ["Real prices", "Timber: IndiaMART (mango ₹380–1,000 per cubic foot). Finish: Moglix. Cartons: Parul Packaging. Wages: UP minimum-wage notice, 1 Oct 2026 (skilled ₹16,251 a month)"],
    ["Fictional parties", "6 customers (C01 distributor + retailers) and 6 suppliers with quoted lead times (S01 says 5 days, backup S02 says 2)"],
    ["What it did", "52 weeks of orders (Nov 2025 – Nov 2026). For each order: check stock against the recipe, order timber, delay the order if material is short, queue work at each workstation"],
    ["Patterns built in on purpose", "Festive peak in October (×1.55); finishing is the bottleneck; S01 late about 4 in 10; about a third of orders hit a shortage; distributor pays in about 66 days"],
    ["Output", "220 orders, 522 purchase orders, 3,744 job steps → we counted the “before” numbers, e.g. 127 of 220 on time = 57.7%"],
    ["Where it is", "data/BDT_Wooden_Decor_Inventory.xlsx in our repo (seeded, so it is reproducible)"],
], [3.5, 13.5])
P("**Say:** “We simulated to measure the size of each problem with counts, not guesses. The patterns came from our research, so the results describe our scenario, not discoveries about a real firm.”", italic=True)

# ---------------- 12 ----------------
H("12. The 45–60 second tools explanation")
T(["Order", "Screen", "Time"], [
    ["1", "v7 deck slide 3, “What we built” (the backbone)", "≈ 25 s"],
    ["2", "n8n workflow list (shivalik-n8n.onrender.com, after login)", "≈ 15 s"],
    ["3", "ERPNext Job Card list (open jobs, one per artisan's trade)", "≈ 15 s"],
    ["Spare", "Slide 19 (A4, “Why these tools”), only if the professor asks why", ""],
], [1.5, 13, 2.5])
BOX("Script (≈140 words)",
    "“We fixed the process first with six rules, then picked one tool per job. **ERPNext** is the single record: every order, recipe, stock item, "
    "timber lot, job and invoice lives here. [show ERPNext] These are today's jobs, one per artisan's trade. **n8n** is where the rules live: "
    "25 workflows in six modules. [show n8n] For example, when an order arrives, n8n checks every material and machine before the owner can promise a date, "
    "and nothing an artisan reports is posted until the supervisor approves. People never log into ERPNext: artisans and the owner use a **Telegram** bot in Hindi, "
    "and office staff can use **Power Apps**. **Make.com** sends the owner a 09:00 summary every morning, and **Gemini** answers questions in Hindi, but read-only. "
    "Everything is live: one real order ran start to finish with 23 of 23 checks passing.”")

H("Where the jobs screen is in ERPNext", 2)
B("**Job cards (one per step, what artisans work on):** bdt-grp-project.m.frappe.cloud/app/job-card → filter Status = Open. "
  "The 6 ready jobs are PO-JOB00040, 00047 (Cutting, Amit Singh), 00056, 00064 (Carving, Mohan Lal), 00073, 00080 (Finishing, Ajay Gupta).")
B("**Work orders (one per product batch):** bdt-grp-project.m.frappe.cloud/app/work-order → MFG-WO-2026-00016 to 00021.")
B("From the menu: search bar → type “Job Card” (or “Work Order”) → open the list. Tip: add the Workstation column (list settings) so the three trades show side by side.")

H("Do we mention Make?", 2)
P("**Yes, in one line.** It is real and running: our scenario “Shivalik N5 – Owner morning digest (09:00)” calls n8n every day at 09:00 and the owner gets the summary on Telegram. "
  "The course is about low-code / no-code, so using two platforms together is a plus. Do not spend demo time on it; open the Make scenario screen only if asked.")
P("**If asked “why Make when n8n can schedule?”:** “On purpose: one simple job, zero cost (about 30 of the free plan's 1,000 operations a month), "
  "and it shows the design is not locked to one vendor: two no-code platforms working on one record.”", italic=True)

# ---------------- 13 ----------------
H("13. Why each tool, and why not the alternatives")
T(["Tool (score /5)", "Why we chose it", "Why not the alternatives"], [
    ["ERPNext (4.60)", "Free, open-source, full manufacturing (recipes, work orders, job cards, timber batches). Priced per site, not per user (Frappe Cloud ₹410–3,600 a month), so 11 artisans cost nothing extra. Every record has a REST API for n8n. Rule fields added without code.",
     "**Odoo (3.85):** charges per user per month, so 14 users is a cost that grows with headcount; manufacturing is a separate app in the paid plan; the free Community edition lacks hosted support and some features. **Tally (3.05):** great for accounts and GST, no job cards or routing. **SAP Business One (2.90):** too heavy and costly for 14 people."],
    ["n8n (4.70)", "Our rules need real logic: the date check looks at every material in the recipe, stock, each supplier's lead time and each workstation's load. n8n lets us write code inside a workflow. Self-hosted, so no fee per run.",
     "Make charges per operation; Zapier is the costliest per task; Power Automate needs a premium licence for web calls."],
    ["Make.com", "One job: the 09:00 trigger, ≈30 of 1,000 free operations a month. Two no-code platforms on one record, no vendor lock-in, zero cost.", "n8n could do it, but this shows the design is open."],
    ["Telegram (4.60)", "Free bot API; tap-buttons, Hindi and voice notes on cheap phones; each person sees only their role's menu.", "WhatsApp (3.25): charges per conversation and needs business verification."],
    ["Power Apps", "Proper Microsoft sign-in for office staff; proves the same rules work on any channel.", "Not in base cost: licences ≈ ₹1,870 per user a month; Telegram does the same free."],
    ["Gemini", "Answers questions in Hindi or English from live data.", "Read-only and limited by role: it can never change a record; people decide."],
], [3, 7, 7])
P("**Odoo in one line:** “Odoo is good, but it charges per user and puts manufacturing in a paid app; ERPNext gives us full manufacturing at one fixed site price, which suits a 14-person firm earning about ₹29 lakh a year of gross margin.”", italic=True)

BOX("Three lines to remember",
    "1. Hypothetical firm, **research-anchored inputs**, simulated baseline, **real working system**, live-measured proof.\n"
    "2. Base case: **₹7.29 L a year**, **payback 4.3 months**, **NPV ₹11 L**. Conservative case loses money, so the key is **adoption, with a named champion**.\n"
    "3. Every number has a label and every calculation re-runs: **python scripts/numbers_check.py**.")

d.save(OUT)
print("saved", OUT)
