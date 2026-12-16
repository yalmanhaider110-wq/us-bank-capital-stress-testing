# Source notes

The three input tables are transcriptions of the 2026 severely adverse results for DB USA Corporation, the U.S. intermediate holding company. Both projections start in 2025 Q4 and end in 2028 Q1. The minimum is the lowest projected ratio over the nine quarters and may occur before the endpoint.

| File | Input | Location |
|---|---|---|
| `endpoints.csv` | CET1 ratio, risk-weighted assets | Company figures 4-3 and 4-4, Fed table A.11 |
| `company_bridge.csv` | Company attribution in basis points | Company figure 5-1 |
| `income.csv` | Cumulative income and losses, original dollar units | Company figure 4-1, Fed table A.11 |

[DB USA Corporation, 2026 biennial company-run stress test, figures 4-1 through 5-1](https://investor-relations.db.com/files/documents/regulatory-reporting/2026/DBUSACorporationBiennialStressTestDisclosureDFAST2026.pdf) · [Federal Reserve, 2026 stress test results, table A.11, printed p. 38](https://www.federalreserve.gov/publications/files/2026-dfast-results-20260624.pdf#page=43)

A ratio recorded as 17.8 means 17.8 percent. One basis point is 0.01 percentage point. RWA is in billions of U.S. dollars. The company reports income in millions and the Fed in tenths of a billion. A positive loss or provision in the income file is an expense. The sign column converts it into a contribution to pre-tax income. The final row is a separately reported total. The company shows dashes for securities and other losses and other revenue. The comparison treats these as zero at displayed precision. The Fed's 0.0 is rounded.

The provision row aligns the closest reported categories (company credit provisions and Fed provisions for loan and lease losses). Securities losses may also differ in classification. PPNR includes non-financial or operational-risk expense where applicable. Fees, interest income, and operating losses already reflected in PPNR are not counted a second time. Loan charge-offs are distinct from provisions. The program preserves each source's total and reports the line-to-total discrepancy.
