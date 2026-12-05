# Shop-floor operations pains of small make-to-order manufacturers, and digital fixes that worked (as of Dec 2026)

Source quality labels: [GOV] = government or official survey/evaluation; [ASSOC] = industry association survey; [ACAD] = university or peer-reviewed; [TRADE] = trade press; [VENDOR] = vendor-published or vendor-commissioned, self-reported and biased toward successes.

## Top-ranked operational pains in SME manufacturing surveys 2022-2026 (with numbers)

### Takeaway
In recent headline surveys, the top concerns are external costs and conditions: trade and tariffs, input costs, health care, labour shortages and late payment. Shop-floor problems such as late delivery, scheduling, rework and paper-based tracking show up mostly in vendor customer surveys and case studies. I found no 2022-2026 national survey that ranks scheduling or OTD as a separate item.

### Cited Findings
- US, NAM Q4 2025 [ASSOC]: trade uncertainty was the top concern at 73.1% overall and 77.3% for firms with fewer than 50 workers. Health care costs came second at 70.2%. 72.8% of SMMs (fewer than 500 employees) paid tariffs on inputs — [NAM Q4 2025](https://nam.org/2025-fourth-quarter-manufacturers-outlook-survey/)
- US, NAM Q1 2025 [ASSOC]: 60.4% of small manufacturers (fewer than 50 employees) named rising raw-material costs as their top concern, and 58.3% named trade uncertainty — [NAM Q1 2025](https://nam.org/2025-first-quarter-manufacturers-outlook-survey/)
- US, NAM Q3 2025 [ASSOC]: 67.5% of small manufacturers named rising health care and insurance costs as their top concern — [NAM Q3 2025](https://nam.org/wp-content/uploads/securepdfs/2025/09/NAM_Q3_2025_Outlook_Write_Up.pdf)
- Japan, SME White Paper 2025/2026 [GOV]: a structural labour shortage is the central theme. The 2026 edition expects SME headcount to fall and recommends using AI and digitalisation to make the best use of labour. Retrieved fragments were partial — [METI 2026 press](https://www.meti.go.jp/english/press/2026/0424_003.html); [METI 2025 press](https://www.meti.go.jp/english/press/2025/0425_001.html)
- India [ASSOC/TRADE]: D&B and GAME estimate ₹10.7 lakh crore (5.9% of GVA) is locked up each year in late payments to MSMEs. A separate estimate puts it at ₹7.34 lakh crore, so the two conflict. In World Bank Enterprise Survey data, 48.14% of MSMEs cite late payment — [D&B report](https://www.dnb.co.in/file/reports/Delayed-Payments-Report.pdf); [Open Magazine](https://openthemagazine.com/columns/msmes-need-liquidity)
- India, MSME Digital Index 2024 [TRADE, survey]: WhatsApp and WhatsApp Business together have 97% usage among MSMEs, which makes WhatsApp the default ordering and communication channel — [Entrepreneur India](https://entrepreneur.com/en-in/news-and-trends/whatsapp-and-whatsapp-business-dominate-msme-landscape-with/476232)
- Supplier reliability at the shop level [VENDOR]: Nezkot said that before ProShop it was late on 20% of orders "due to over scheduling and materials that weren't arriving on time" — [ProShop](https://proshoperp.com)
- Paperwork burden [VENDOR]: East Branch Engineering spent nearly 30 hours a week on paperwork. GZero "used to often lose inspection sheets, job travelers" — [ProShop East Branch](https://proshoperp.com/case/east-branch-engineering-and-manufacturing/); [GZero PDF](https://proshoperp.com/wp-content/uploads/2024/02/Case-Study-GZero.pdf?x59211)
- ERP adoption pain [VENDOR]: in MRPeasy's study of 70 customers, data cleanup and migration was a major challenge for 25%. The median implementation took 2 months. The authors note the sample over-represents successes — [MRPeasy ERP statistics](https://www.mrpeasy.com/blog/erp-statistics-manufacturing/)

### Inferences
- The external pains (tariffs, costs, payments) are outside a workshop's control. The controllable pains are late jobs from overloading the schedule, missing materials, lost paper travelers and cash tied up by slow invoicing and collection.
- WhatsApp is the main order channel in India, so ordering tools that work through WhatsApp start closer to how customers already behave than B2B portals do.

### Gaps
- I did not retrieve VDMA SME data, the CMIE/MSME ministry operations surveys, or China/Vietnam/Bangladesh/Italy/Africa/LatAm surveys that rank OTD or scheduling. They are not covered.
- I found no survey numbers on customer concentration among small make-to-order firms.
- I did not research ONDC B2B uptake by manufacturers.

## Which interventions show measured gains (OTD %, lead time, WIP) and at what cost?

### Takeaway
The most consistent measured gains come from three kinds of intervention: (1) visualising the real schedule and capacity with a job-shop ERP/MRP (reported OTD going from roughly 75% to 93-95%), (2) QRM or TOC flow changes (lead time down 50-75%, OTD from about 70% to 95%+), and (3) low-cost IoT monitoring of machine stoppages (Asahi Tekko: +34% output). Nearly all of this evidence is self-reported. The government programme evaluations measure reach, not OTD.

### Cited Findings
**Scheduling, ERP and MRP**
- ProShop [VENDOR]: Hibshman went from mid-70s% OTD to above 85% in 2 months and 93% after a year. Trillium went from about 75% to above 95%. Nezkot went from 20% late to 95% OTD. Coastal Machine reports OTD up 30-40%, quoting 30-40% faster and about 20% more throughput over 8 months — [ProShop](https://proshoperp.com); [Coastal case](https://www.casestudies.com/company/proshop/case-study/coastal-machine-supply-customer-case-study); [MMS](https://mmsonline.com/articles/how-to-scale-a-job-shop-for-growth-with-fewer-people)
- MRPeasy customer surveys [VENDOR]: on-time delivery improved by 37% on average in one survey and 39% in another, so the releases conflict. Kirkpatrick Group cut delivery time from up to 30 days to 1-3 business days — [MRPeasy survey 2025](https://www.mrpeasy.com/blog/customer-survey-2025); [Food Dive PR](https://www.fooddive.com/press-release/20230414-mrpeasy-customers-report-improvements-in-on-time-deliveries-and-overall-per)
- Tulip [VENDOR]: a Forrester TEI study commissioned by Tulip reports a 70% defect reduction across composite customers. VEKA cut barcode-related quality escapes by 88% and scrap from wrong dies by 96%. TICO cut inspection and rework time by 50-60%. A tool manufacturer cut the time to find a defect's source from 5 days to 30 minutes. These are mid-to-large firms — [Forrester TEI](https://tulip.co/ebooks/forrester-total-economic-impact-of-tulips-frontline-operations-platform/); [VEKA](https://tulip.co/case-studies/veka/); [TICO](https://www.casestudies.com/company/tulip-interfaces/case-study/tico-tractors-reduced-quality-inspection-and-rework-time-by-60)

**Flow methods: QRM and DBR**
- QRM [ACAD/TRADE, UW-Madison linked]: Pointe Precision cut lead time from 33 to 13 days in some areas, cut defects (ppm) by 48%, and cut lead time by about 75% in its most advanced cell. Aztalan Engineering (about 70 staff) cut finished-goods inventory by more than $1M in the first year of smaller batches. QRM advocates claim 50-75% lead-time cuts on average — [UW news](https://news.wisc.edu/uw-madison-research-helps-firm-slash-lead-times-expand-into-new-markets); [Manufacturing.net](https://www.manufacturing.net/operations/article/13108020/case-study-how-qrms-strategies-helped-a-manufacturer-gain-a-leading-edge); [MMS Aztalan](https://mmsonline.com/articles/aztalan-aims-for-rapid-adjustment)
- TOC/DBR [TRADE]: OTD went from the low 70s% to 95%+ in one case and from the low 60s% to 95%+ in another. Neither firm is confirmed as a job shop — [SupplyChain247](https://www.supplychain247.com/article/fast_results_using_toc_for_demand_driven_manufacturing)
- DBR for job-shop fabrication [TRADE] simplifies scheduling. The excerpt gives no figures — [The Fabricator](https://www.thefabricator.com/thefabricator/article/shopmanagement/scheduling-by-constraint-in-metal-fabrication)

**Kaizen with IoT retrofit (Japan)**
- Asahi Tekko, a Toyota supplier, began in 2014 by retrofitting old machines with cheap sensors and Raspberry Pi devices that send stop time, count and cycle time to the cloud. Output rose 34% on average across 80 lines (maximum 128%). It avoided about ¥300-400M of equipment investment and cut labour cost by more than ¥100M a year. Power savings are reported as 22% (METI) or 42% (later article), so sources conflict. The spin-off i Smart Technologies sells the system as iXacs to about 200 companies — [@IT](https://atmarkit.itmedia.co.jp/ait/articles/1705/23/news012.html) [TRADE]; [JETRO PDF](https://www.jetro.go.jp/ext_images/_News/announcement/2021/d38074f8efc798ae/iSmart_Technologies_en_r.pdf) [GOV]; [METI Chubu](https://www.chubu.meti.go.jp/d12cn/03_kigyo/pdf/03.pdf) [GOV]; [J-Net21](https://j-net21.smrj.go.jp/special/webmagazine/enterprise/20180830.html) [GOV agency]

**Government programmes**
- Germany, Mittelstand-Digital Zentren [GOV]: reached about 360,000 companies from 2021 to end-2025. The external interim evaluation (Nov 2025) confirms the centres work well as broad, sector-specific support. It reports reach and qualitative effectiveness, not OTD or lead time. The evaluation runs to March 2028 — [BMWE Nov 2025](https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Pressemitteilungen/2025/11/20251120-externe-evaluation-bestaetigt-wirksamkeit-des-netzwerks-der-mittelstand-digital-zentren.html); [BMWE Mar 2025 evaluation](https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Pressemitteilungen/2025/20250306-evaluation-zeigt-foerderprogramme-fuer-digitalisierung-des-mittelstands-wirken.html)
- India [TRADE, survey]: the MSME Digital Index 2024 reports about 68% business growth after digital adoption. This is self-reported and correlational — [BusinessWorld](https://businessworld.in/article/msmes-witness-68-growth-in-business-post-digital-tech-adoption-repor-524575)

**Failures and caveats**
- An older estimate [ACAD citing Trunick, 1999] says about 40% of ERP installs reach only partial implementation and about 20% are scrapped. Small firms were put off by larger firms' partial failures — [Oregon thesis/lit](https://scholarsbank.uoregon.edu/xmlui/bitstream/handle/1794/25130/Stewart_2019.pdf)
- I found no current, rigorous SME-specific ERP failure rate. Vendor samples are biased toward successes — [MRPeasy 70 cases](https://www.mrpeasy.com/blog/erp-statistics-manufacturing/)

**Cost**
- Asahi Tekko's approach used commodity sensors, Raspberry Pi and smartphones specifically to keep initial investment low — [@IT](https://atmarkit.itmedia.co.jp/ait/articles/1705/23/news012.html)

### Inferences
- The reported ERP gains seem to come from making load against capacity visible and stopping the shop from overloading its schedule. Software features matter less. TOC/QRM results suggest a big part of the gain comes from reducing WIP and releasing work only when there is capacity.
- Treat the ProShop, MRPeasy and Tulip numbers as upper bounds.

### Gaps
- Not covered: Katana, Odoo, ERPNext and Zoho case metrics, Zetwerk/Bizongo platform performance, Jaipur Rugs operations metrics, and Chinese, Vietnamese, Bangladeshi, Italian, African and LatAm cases.
- I found no independent cost-per-OTD-point figures. Subscription prices were not gathered.

## What patterns transfer to a 14-person woodcraft workshop?

### Takeaway
The patterns that transfer best are cheap and focused on visibility: a single job list with promised dates, a finite load view of the bottleneck (often finishing or drying), WIP limits and release control in the DBR/QRM style, a digital traveller with photo quality checks, and order capture from WhatsApp. Heavy MES or ERP rollouts are likely to fail at this size.

### Cited Findings
- Over-scheduling and late materials drove 20% late orders at a small shop, and fixing schedule visibility got it to 95% OTD [VENDOR] — [ProShop](https://proshoperp.com)
- Smaller batches cut finished-goods inventory by more than $1M at a 70-person shop [TRADE] — [MMS Aztalan](https://mmsonline.com/articles/aztalan-aims-for-rapid-adjustment)
- Cheap retrofit sensors and phone dashboards raised output 34% on legacy machines [TRADE/GOV] — [J-Net21](https://j-net21.smrj.go.jp/special/webmagazine/enterprise/20180830.html)
- The median small-firm ERP go-live took 2 months, and data cleanup was the main hurdle [VENDOR] — [MRPeasy](https://www.mrpeasy.com/blog/erp-statistics-manufacturing/)
- 97% WhatsApp usage among Indian MSMEs [TRADE] — [Entrepreneur India](https://entrepreneur.com/en-in/news-and-trends/whatsapp-and-whatsapp-business-dominate-msme-landscape-with/476232)

### Inferences
- For a 14-person shop: pick one constraint (for example, finishing), schedule it in finite terms, and release jobs to the floor only as fast as it can take them (DBR-lite). Measure OTD weekly against the promised date. Quote lead times from the current queue at the constraint. Log reasons for rework and stoppages from a phone, which is the Asahi Tekko idea without sensors. Turn WhatsApp orders into structured sales orders through a bot plus ERPNext.
- Start with clean item and BOM masters, since data migration is the most common hurdle.

### Gaps
- I found no published case of a woodcraft or furniture micro-workshop with measured OTD or lead-time results.
