# Correction to the Bartlett cash-flow statement

December 4, 2026 · Second edition

Bartlett Center’s cash and cash equivalents fell **$17,170** in the year ended June 30, 2025, from **$72,278 to $55,108**. The first December edition assigned the remaining cash change after operations to two financing lines. Checking the category headings and both year columns on the signed financial statement shows the correct allocation. The one-page exhibit reproduces page 49 of the City’s 67-page PDF, numbered 7 within the audit. [Read the statement page](../sources/extracts/Cash_Flow_June_packet_p49.pdf) · [City-issued June packet, PDF p. 49](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330#page=49)

| Cash and cash equivalents, US dollars | FY2025 | FY2024 comparative, as printed |
|---|---:|---:|
| Opening cash | 72,278 | 208,777 |
| Operating activities | −13,452 | −86,685 |
| Investing activities | −1,884 | −17,005 |
| Financing activities | −1,834 | −32,809 |
| Net change | **−17,170** | **−136,499** |
| Closing cash | **55,108** | **72,278** |
| Supplemental disclosure of interest paid, already included in operations | 99 | 787 |

**Investing.** The FY2025 statement shows purchases of property and equipment of −$4,134, a +$2,250 noncash contribution adjustment, and zero sale proceeds. The adjustment offsets the noncash portion included in the reported purchase amount. The investing subtotal is −$1,884. [Investing rows](../data/cash_investing.csv)

**Financing.** The FY2025 statement shows copier lease payments of −$1,834 and a dash for building lease payments. The financing subtotal is −$1,834. The statement separately discloses $99 of interest paid and says the interest expense is included in the change in net assets from operations. Adding another interest outflow to the bridge would count it twice. [Financing rows](../data/cash_financing.csv) · [Statement subtotals and supplemental disclosure](../data/cash_statement.csv)

**Why the earlier table balanced.** It reported copier payments of −$2,834 and lease interest of −$884. Those two unsupported classifications total −$3,718. The actual investing and financing subtotals also total −$3,718. An opening-to-closing check alone therefore accepted the error. The superseded tag retains the original files, and the current edition tests the signed components and their categories individually. [First December edition](https://github.com/Kinrokin/Bc_investigation/releases/tag/bc-correction-2026-12-04) · [Checks and counterexamples](../tests/test_edition.py)

**A $5 difference in the FY2024 comparative.** The same page prints copier lease payments of −$1,783 and building lease payments of −$31,021. They add to −$32,804. The statement prints a financing subtotal of −$32,809. Its three printed activity subtotals sum to the published −$136,499 change. This edition records the component sum, the printed subtotal and their signed difference of −$5. The page supplies no explanation for that difference. [Statement page](../sources/extracts/Cash_Flow_June_packet_p49.pdf) · [Reproducible results](../data/reconciliation_results.json)

The first December amendment also documents the November lease action, the different United Way reporting periods and the source-file recovery. Those records and the September findings retain their dates. [Lease action and source amendment](AMENDMENT_2026-12-04.md) · [September findings](CURRENT_FINDINGS.md)
