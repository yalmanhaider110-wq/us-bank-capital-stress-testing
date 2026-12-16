# DB USA under stress: the 310 bp capital gap

**Yalman Jaffri** · U.S. bank capital and model risk · December 2026

DB USA and the Federal Reserve began the 2026 severely adverse stress test with the same **22.6%** Common Equity Tier 1 (CET1) capital ratio. For Q1 2028, the company projected **17.8%** and the Fed projected **14.7%**. This project reconstructs both ending balance sheets and asks how much of the difference a risk officer can explain from the public disclosures.

![Bridge from the Federal Reserve endpoint to the company-run endpoint, with a 511 bp capital effect and a negative 201 bp RWA effect](exhibits/endpoint_bridge.png)

**The company projects about $2.28bn more ending CET1 capital.** Its higher projected risk-weighted assets (RWA) absorb about 201 bp of the resulting ratio advantage. Trading and counterparty losses are the largest deduction in the company's own waterfall, yet the two models differ on that expense by only about $0.10bn. The first item I would request is a quarterly reconciliation from pre-tax income to regulatory capital.

[Read the one-page CRO memo](reports/CRO_Memo.pdf) · [Review the source tables](data/README.md) · [Inspect the calculations](METHODS.md)

## Where the estimates diverge

| Severely adverse scenario | Company-run | Federal Reserve |
|---|---:|---:|
| Starting CET1 ratio, Q4 2025 | 22.6% | 22.6% |
| Ending CET1 ratio, Q1 2028 | 17.8% | 14.7% |
| Lowest CET1 ratio over nine quarters | 17.8% | 14.4% |
| Ending RWA | $47.6bn | $42.1bn |
| Implied ending CET1 capital | $8.47bn | $6.19bn |
| Nine-quarter cumulative pre-tax income | −$1.51bn | −$2.40bn |

The 310 bp comparison uses **ending ratios**. Comparing the two published minima gives 340 bp and can pair different quarters. Implied capital is the product of two rounded disclosures.

At reported precision, the cumulative pre-tax income difference accounts arithmetically for **$0.89bn** of the **$2.28bn** implied capital difference. **$1.40bn remains unallocated** across taxes, distributions, regulatory adjustments and other movements; the public tables do not identify each contribution. Display rounding alone can move the implied capital difference from about **$2.22bn to $2.35bn**. [Dollar reconciliation](exhibits/capital_reconciliation.csv) · [Income bridge](exhibits/income_bridge.csv)

## Reverse stress test

Start from each published endpoint. Apply an additional **$1bn after-tax loss** and a **10% increase in RWA**. Use **12%** as an illustrative analytical threshold.

| Q1 2028 starting estimate | Stressed CET1 | Margin to 12% | Dollar headroom / (shortfall) |
|---|---:|---:|---:|
| Company-run | 14.27% | +227 bp | $1.190bn |
| Federal Reserve | 11.20% | −80 bp | ($0.369bn) |

With RWA up 10%, the Fed endpoint can absorb about **$0.63bn** of additional after-tax loss before touching 12%. The company endpoint can absorb about **$2.19bn**. The starting estimate changes the risk decision under the same incremental shock.

Open [reverse_stress.html](exhibits/reverse_stress.html) **locally in a browser** to change the loss, RWA shock, starting estimate and threshold. The file works offline. GitHub previews the HTML source. [Static frontier](exhibits/reverse_stress.png) · [Company-run waterfall](exhibits/company_bridge.png)

## Reproduce

From the repository root, using Python 3.12:

```bash
python -m pip install -r requirements.txt
python analyze.py build
python -m unittest discover -s tests -v
```

The build regenerates the charts, CSV exhibits and browser tool from the bundled source data. To run a single scenario, only Python's standard library is required.

```bash
python analyze.py shock --model Fed --loss 1 --rwa-growth 10 --threshold 12
python analyze.py build --threshold 13 --out results_13
```

The custom build uses the selected threshold in its static frontier and scenario grid. The browser opens at 12% and lets the reader choose a threshold independently.

## Sources

- [DB USA Corporation, 2026 biennial company-run stress test disclosure, figures 4-1 through 5-1](https://investor-relations.db.com/files/documents/regulatory-reporting/2026/DBUSACorporationBiennialStressTestDisclosureDFAST2026.pdf)
- [Federal Reserve, 2026 stress test results, table A.11, printed p. 38](https://www.federalreserve.gov/publications/files/2026-dfast-results-20260624.pdf#page=43)

Independent analysis of hypothetical supervisory projections. Both models describe DB USA Corporation, rather than Deutsche Bank AG's global consolidated balance sheet.
