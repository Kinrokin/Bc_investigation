# Bartlett / Horace Mann investigation

Robert King investigated the financial record and public decisions surrounding the Bartlett Center and the Horace Mann Community Center in St. Joseph, Missouri. The published financial statements reconcile. The circumstances of LaTonya Williams's departure from Bartlett remain disputed.

**Start with the [December 4 amendment](docs/AMENDMENT_2026-12-04.md).** It documents the November lease action, traces FY2025 cash from $72,278 to $55,108, and corrects the source inventory. The [September findings](docs/CURRENT_FINDINGS.md) retain their original time cutoff.

- [Project case and Robert's contribution](portfolio/CASE_STUDY.md)
- [Financial tables and source pages](data/README.md)
- [Public source library](sources/README.md) and [verified recovery register](release/source-register.json)
- [Methods and limits](docs/METHOD_AND_LIMITS.md) and [remaining evidence questions](docs/RECORDS_AND_WITNESSES.md)
- [Historical September release](https://github.com/Kinrokin/Bc_investigation/releases/tag/bc-investigation-2026-09-28)

## Reproduce the correction

Python 3.10 or later runs the arithmetic, tests and local edition check without network access.

```sh
python scripts/reconcile.py
python -m unittest discover -s tests
python scripts/package_edition.py --out dist
```

The last command checks the reviewed release inventory, compares the distributed financial results with a fresh calculation, and writes the reader ZIP and SHA-256. After extracting the ZIP, run the same command with `--verify-only` in place of `--out dist`. The independent anchors come from the cited source pages. A failed comparison prints the exhibit and period.

## Authorship

Robert King directed the investigation and interpretation. AI assisted with organizing sources, drafting, numerical checks and producing artifacts. Each public record retains its issuer's attribution. The September migration record and earlier publication logs preserve the history of the project.
