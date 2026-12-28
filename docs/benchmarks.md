# Federal Reserve benchmark plan

These published figures are external validation targets, not new project findings. The 2025 report uses `weight`; compare the same eligible population and round to the published whole percent. Document numerator, denominator, n, weight sum, unrounded estimate, code version, and any discrepancy before releasing results. Rounding boundaries and changes in source versions can explain some differences; investigate rather than force agreement.

| Metric | Variable and numerator | Eligible denominator | Published target | Reference |
| --- | --- | --- | --- | --- |
| Switched to cheaper products because of higher prices | `INF3_a=1` | All adults | 62% | [Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) |
| Used less or stopped using products | `INF3_b=1` | All adults | 60% | [Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) |
| Delayed a major purchase | `INF3_e=1` | All adults | 46% | [Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) |
| Reduced savings | `INF3_c=1` | All adults | 41% | [Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) |
| Used BNPL in past year | `BNPL1=1` | All adults | 16% | [Appendix B, BNPL1](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-b.htm) |

Each benchmark will be implemented as an independent test with a named source and compared to the published whole percentage after applying the publication's rounding convention; no benchmark calculations have been performed yet. Use codebook labels and the survey questionnaire when defining missingness and eligibility. `INF3_g` is excluded from this benchmark set because its eligibility is conditional and the table and appendix display different denominators.
