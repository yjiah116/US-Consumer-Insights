# Technical methodology appendix

The historical extension uses separate annual cross-sectional SHED weights and keeps BLS CPI and BEA regional price parities as separate aggregate sources. Its codebook comparison, denominators, source versions and limitations are documented in [extension methodology](../docs/extension_methodology.md). The focused [income diagnostic](research_extension/income_diagnostic_report.md) compares model blocks on a fixed sample and reports an observed-profile overlap check; neither establishes a causal mechanism.

## Measurement and lineage

The research starts from the checksum-verified official 2025 SHED Stata file and codebook. The ingestion pipeline preserves numeric response codes and a respondent-variable missing-tag sidecar locally; source files, row-level outputs and sidecars are not part of the proposed publication set. Descriptive scripts select an explicit variable allowlist, apply question-specific eligibility and generate aggregate CSVs. The dashboard reads four approved aggregate files through a schema and variable guard. See [provenance](../docs/data_provenance.md), [dictionary](../docs/data_dictionary.md), [routing](../docs/verification_checklist.md) and [traceability](../docs/analysis_traceability.md).

`INF3_a`, `INF3_b` and `INF3_e` are separate yes/no actions attributed to price increases; multiple actions are permitted. BNPL adoption uses all adults; follow-up items use past-year BNPL users. Most-important-reason missingness is reported separately without an assumed cause. Valid n, eligible n and missing n remain distinct. Suppressed categories have numerator, weighted percentage and related fields blanked, including a complementary category for BNPL5. This prevents simple subtraction within the approved table, not reconstruction using arbitrary external data.

## Estimation and interpretation

The descriptive percentage is 100 × sum of cross-sectional weights among valid yes responses divided by the sum of weights among valid eligible responses. Unweighted n is a count, not a sum of weights. Weight-only Kish effective n describes weight dispersion and is not a complex-design variance estimate. Published benchmarks match at whole-percent rounding, not exactly before rounding.

Three logistic specifications are compared: M1 age and education; M2 adds income, employment and household composition; M3 adds contemporaneous emergency funds and financial well-being. Models use released positive weights and all 12,934 released model records. Model-standardized percentages set one category at a time and average predicted probabilities over the weighted observed covariate distribution. They are population-standardized model summaries, not individual predictions or causal effects. Some joint cells are sparse and standardization can rely on poorly supported combinations.

| Finding | What it establishes | What it does not establish |
| --- | --- | --- |
| Observed age 35–44 versus 75+: 55.2% versus 24.9% | A weighted descriptive difference in these released data | An effect of age or a statistically significant difference |
| M3 standardized age 35–44 versus 75+: 50.6% versus 33.7% | A narrower, still visible model-based contrast | That covariate adjustment removes confounding |
| High versus lowest income: M2 −12.4 pp; M3 +7.8 pp | The comparison is sensitive to the specification | That changing income changes delay, or that one model is causally correct |
| Excluding flagged survey inputs: maximum 0.40 pp change; excluding top 1% approximate Cook distances: maximum 3.21 pp change | Sensitivity of displayed age/income standardized probabilities to these defined scenarios | Robustness to all unmeasured bias or complex-survey inference |

The independently implemented SciPy weighted likelihood and standardization checks cover eight selected M2/M3 model comparisons; see [model reconciliation](portfolio_audit/model_reconciliation.csv). Across displayed age and income probabilities, the largest change was 1.70 pp in the unweighted scenario and 0.24 pp when excluding 52 outcome-imputed records. These and the flag and influence scenarios above are defined stress tests, not significance tests; the unweighted scenario also changes the standardization population. Strata, cluster and replicate weights were not identified; no fully design-adjusted model standard errors or intervals are claimed. More detail and exact scenario definitions appear in the [model report](advanced_analysis/advanced_report.md) and [specification](../docs/advanced_model_specification.md).

## External context and original contribution

NIST's [2025 unit pricing guide](https://doi.org/10.6028/NIST.SP.1181e2025) informs the design of a test of price comparison; CFPB's [BNPL explainer](https://www.consumerfinance.gov/ask-cfpb/what-is-a-buy-now-pay-later-bnpl-loan-en-2119/) informs payment-comprehension and fee guardrails. Neither establishes outcomes for this project. Federal Reserve benchmark metrics are previously published; subgroup contrasts, model comparisons, sensitivity analysis and business-use framing are independent secondary analyses of the public survey, not findings commissioned or endorsed by the Federal Reserve or Ipsos.

The Federal Reserve's [data page](https://www.federalreserve.gov/consumerscommunities/shed_data.htm) states that `BK58` was removed, while the downloaded source version contained it. The discrepancy has not been resolved with the agency; its values are not used or published. The official CSV also has separately documented parsing problems; the Stata source is used.
