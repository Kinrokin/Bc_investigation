# December 4, 2026 · Bartlett / Horace Mann correction

The November 23 regular council minutes record adoption of Bill 322-26, Resolution 5736, affirming execution of the YMCA lease for use and occupation of Horace Mann Community Center. The September edition had described a tentative arrangement. The December 7 agenda schedules approval of minutes. As of this amendment, that meeting is prospective. [November 23 regular minutes, item 21, PDF p. 5](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_11232026-3430#page=5) · [December 7 agenda, PDF p. 1](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Agenda/_12072026-3436#page=1)

Bartlett's board and LaTonya Williams gave different accounts of her separation. The City's September 21 statement denied requesting her resignation. The later lease action supplies no new evidence resolving those accounts. The detailed lease terms require the signed agreement. [Board and Williams accounts](https://www.kq2.com/news/2026/09/21/bartlett-center-board-says-williams-resigned-williams-thats-not-accurate/) · [City statement](../sources/originals/City_September21_2026_Statement.pdf)

## How $72,278 became $55,108

| FY2025 cash movement | US dollars |
|---|---:|
| Beginning cash | 72,278 |
| Operating activities | −13,452 |
| Copier lease payments | −2,834 |
| Lease interest paid | −884 |
| Total cash change | **−17,170** |
| Ending cash | **55,108** |

The reported $263,980 decrease in net assets belongs to a different accounting measure. The two financing lines complete the cash bridge. The six contribution-and-grant categories fell $512,652 in total. The $321,135 change in the government-grant category has no award-level allocation in the inspected statement. [Audited activities, packet p. 47](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330#page=47) · [Audited cash flows, packet p. 49](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330#page=49) · [Operating rows](../data/cash.csv) · [Financing rows](../data/cash_financing.csv)

## Two United Way measures with different periods

| Measure | Earlier | Later | Change |
|---|---:|---:|---:|
| Bartlett's recognized revenue, FY2024 to FY2025 | $34,390 | $37,226 | +$2,836 |
| United Way's 2025 allocation to approved 2026 allocation | $34,390 | $33,840 | −$550 |

United Way's report separately lists a $7,200 Bartlett assessment award and shows $7,200 paid to date. That line gives no payment date. Adding it to a fiscal year's revenue or interpreting the $550 as a decline in all United Way support would extend beyond these records. [United Way annual report, PDF p. 11](https://www.stjosephunitedway.org/sites/stjosephunitedway/files/2025AnnualReport_Digital.pdf#page=11) · [Audited activities, packet p. 47](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330#page=47)

## What changed in the source edition

The September release ZIP had six zero-byte entries. Its SHA-256 was `083bfab53fd001f08fd16a0a052cea512163c62d6e6f01ddb9a8b958eb873622`. It remains available as a dated edition. The current source register identifies the files individually.

| September entry | Where to obtain or verify it now |
|---|---|
| June city packet | [Issuer, 67 pages](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330) · Download matched the recorded September SHA-256. |
| United Way 2024 and 2025 annual reports | [2024](https://www.stjosephunitedway.org/sites/stjosephunitedway/files/2024_Annual_Report_Final.pdf) · [2025](https://www.stjosephunitedway.org/sites/stjosephunitedway/files/2025AnnualReport_Digital.pdf) · Both matched the recorded September digests. |
| Independent audit extract | [Parent pages 41–67](https://www.stjosephmo.gov/AgendaCenter/ViewFile/Minutes/_06222026-3330#page=41) · Verified a fresh 27-page derivative. The original extract bytes remain unidentified. |
| Earlier Bartlett companion | [Verified historical object](https://github.com/Kinrokin/data-center-water-audit/blob/ac3087d40ec0017c420684a57745f6a4b813d184/portfolio/bartlett-record/Bartlett_Portfolio_Companion.zip) · All 25 members passed a CRC check and the ZIP matched the September migration digest. |
| Earlier Git portfolio ZIP | Unrecovered. Expected SHA-256 `e01bdd8e483d7037f92cf3dfd12e81266d7c822d109f0fff817cecb169cf6298`. The companion is a different archive. |

The correction links these originals at their sources. Optional local retrieval checks their identity before saving them. To include the audit extract, install pypdf in your Python environment and run the following command with an output folder of your choice.

```sh
python scripts/recover_sources.py --dest ../bartlett-verified-sources --extract-audit
```

[Source identities and page counts](../release/source-register.json) · [Historical September release](https://github.com/Kinrokin/Bc_investigation/releases/tag/bc-investigation-2026-09-28) · [September findings](CURRENT_FINDINGS.md)
