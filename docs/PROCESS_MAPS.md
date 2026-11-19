# Process maps (AS-IS and TO-BE)

Technical reference for the prototype. Company is hypothetical (Shivalik Woodcraft Works); data is synthetic.
Tags on TO-BE steps: **[Auto]** system does it · **[Manual]** person does it, recorded in ERP · **[Decision]** human decides, system suggests (R5).
AS-IS steps are from the research brief; problem markers ⚠ point to the root cause they show.

## 1. Order-to-cash: AS-IS

```mermaid
flowchart LR
  subgraph D[Distributor]
    A1[Sends order on WhatsApp]
  end
  subgraph O[Owner]
    A2[Accepts, promises date from memory ⚠ no check]
    A10[Chases payment by phone]
  end
  subgraph S[Supervisor / floor]
    A3[Checks notebook + shelf]
    A4[Shortage found at cutting ⚠ too late]
    A7[Build; progress said verbally]
    A8[Packing finds carton shortage ⚠]
    A9[Dispatch, handwritten challan ⚠ no batch]
  end
  subgraph AC[Accountant]
    A11[Invoice in Excel/Tally, re-typed]
  end
  A1-->A2-->A3-->A4-->A7-->A8-->A9-->A11-->A10
```

## 2. Order-to-cash: TO-BE

```mermaid
flowchart LR
  subgraph D[Distributor]
    B1[Order via form / webhook N1]
    B12[Gets confirmation + dispatch notice with batches N4]
  end
  subgraph SYS[ERPNext + n8n]
    B2[Auto: validate SKU/qty, create Sales Order, NO date]
    B3[Auto: material + capacity check R1]
    B4[Auto: suggest promise date = latest supplier date + production time]
    B9[Auto: Delivery Note -> Sales Invoice same day]
    B11[Auto: receivables reminder; 9 am briefing N5]
  end
  subgraph O[Owner]
    B5[Decision: confirm or change date R5]
  end
  subgraph S[Supervisor]
    B7[Manual: QC inspection, rejects to Rejected wh]
    B8[Manual: review artisan updates, post stock R4]
  end
  subgraph AR[Artisans]
    B6[Manual: Telegram buttons - start, cumulative qty, problem N3]
  end
  B1-->B2-->B3-->B4-->B5-->B6-->B8-->B7-->B9-->B12
  B5-->B12
  B9-->B11
```

| Step | Tag | Rule |
|---|---|---|
| Order intake, SO without date | Auto | R1 |
| Material + capacity check, date suggestion | Auto | R1 |
| Confirm promise date | Decision | R5 |
| Artisan progress | Manual (record only) | R4 |
| Stock-affecting posting | Manual (supervisor) | R4 |
| QC | Manual | — |
| DN, invoice, dispatch notice with batches | Auto | R3 |
| Payment follow-up | Auto reminder + Manual call | — |

## 3. Procure-to-produce: AS-IS

```mermaid
flowchart LR
  subgraph O[Owner]
    C1[Phones S01 when shortage found ⚠ late]
    C3[Phones S02 days later ⚠ ad hoc]
  end
  subgraph SUP[Suppliers]
    C2[S01 delays; date never recorded ⚠]
    C4[Goods arrive]
  end
  subgraph S[Store / floor]
    C5[No inspection record, no batch ⚠]
    C6[Hardware/cartons run out unnoticed ⚠]
  end
  C1-->C2-->C3-->C4-->C5
  C6-.->C1
```

## 4. Procure-to-produce: TO-BE

```mermaid
flowchart LR
  subgraph SYS[ERPNext + n8n]
    E1[Auto: shortage list from Production Plan R1]
    E2[Auto: RFQ to S01 + S02, quote comparison]
    E5[Auto: supplier link per PO N2]
    E7[Auto: if late vs need date, alert owner with backup comparison R2]
    E10[Auto: reorder-level reminder only R6]
  end
  subgraph O[Owner]
    E3[Decision: pick supplier, reason recorded R5]
    E8[Decision: switch to backup?]
  end
  subgraph SUP[Supplier]
    E6[Manual: confirm or change date on link]
  end
  subgraph ST[Storekeeper / supervisor]
    E9[Manual: count, receipt with batch no. R3]
    E11[Manual: two-bin for hardware/cartons R6]
  end
  E1-->E2-->E3-->E5-->E6-->E7-->E8-->E9
  E11-->E10
```

| Step | Tag | Rule |
|---|---|---|
| Shortage list | Auto | R1 |
| Quote comparison (price, total, date fit) | Auto | R2 |
| Supplier choice + reason | Decision | R5 |
| Supplier date confirmation | Manual (supplier) via link | R2 |
| Late alert + backup option | Auto | R2 |
| Goods receipt with batch | Manual | R3 |
| Two-bin items | Manual; ERP holds reorder level as reminder only | R6 |

Note: in the Excel, two-bin = Yes for glue, sandpaper, hooks, kits, screws, hinges, brackets, felt pads, both cartons;
No for handles (HW-01), acrylic inserts, finish. The prototype follows the Excel.
