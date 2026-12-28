# Research Plan: U.S. Consumer Insights

## Decision context

This portfolio project examines how U.S. adults reported responding to higher prices in the 2025 Survey of Household Economics and Decisionmaking (SHED). It is designed to demonstrate a market-research workflow: documented secondary-data analysis, weighted estimates, subgroup comparison, transparent statistical modeling, and actionable—but appropriately qualified—business implications.

The SHED is sponsored by the Federal Reserve Board and was collected by Ipsos through its probability-based KnowledgePanel. The analytical population is U.S. adults represented by the 2025 cross-sectional public-use sample. Results will describe associations in survey responses; they will not establish that prices, demographics, or financial circumstances caused an outcome.

## Objectives and research questions

| ID | Research question | Primary measures | Method | Planned output |
| --- | --- | --- | --- | --- |
| RQ1 | How do higher prices influence consumer purchasing and financial coping behavior? | `INF4`; `INF3_a`–`INF3_g` | Weighted prevalence estimates with 95% confidence intervals; ranked action chart | Price-response overview and executive finding |
| RQ2 | How do price-driven behaviors differ by age and household income? | RQ1 measures; `ppagecat`, `ppinc7` | Weighted crosstabs, within-group proportions, confidence intervals, design-aware association tests where supportable | Age/income comparison tables and charts |
| RQ3 | Which factors are associated with delaying a major purchase because of higher prices? | Outcome: `INF3_e`; predictors: `ppagecat`, `ppinc7`, `INF4`, `I20`, `I21_a`, `I21_b`, `ppemploy`, `ppeducat`, `ppreg4` | Weighted descriptive comparisons; optional pre-specified weighted logistic regression with adjusted associations, diagnostics and sensitivity checks | Association model, adjusted-probability chart, limitations note |
| RQ4 | Who used Buy Now, Pay Later (BNPL), and why? | `BNPL1`; `BNPL4_a`–`BNPL4_g`; `BNPL5`; optionally `BNPL6_a`–`BNPL6_g`, `BNPL3`, `BNPL3A`, `BNPL1A` | Weighted user prevalence by age/income; weighted reason shares among eligible BNPL users; explicit eligible denominators | BNPL profile and motivations chart |
| RQ5 | What recommendations follow for consumer-facing businesses and researchers? | Synthesized evidence from RQ1–RQ4 | Evidence-to-implication framework; distinguish observed behavior from recommendations | Executive summary and recommendation matrix |

## Variable map and analysis rules

### Core outcomes

| Concept | Variables | Definition for this project |
| --- | --- | --- |
| Perceived price impact | `INF4` | Five-level response to whether changes in prices paid versus last year made the respondent's financial situation worse, better, or had little/no effect. |
| Price-response actions | `INF3_a`–`INF3_g` | Binary actions attributed by respondents to higher prices: switch to cheaper products, use/consume less, reduce savings, borrow more, delay a major purchase, work more/add a job, and ask for a raise. |
| Major-purchase delay | `INF3_e` | Binary primary outcome for RQ3. It is specifically a reported delay due to price increases in the prior 12 months. |
| BNPL use | `BNPL1` | Binary past-year BNPL use. |
| BNPL motivations | `BNPL4_a`–`BNPL4_g`, `BNPL5` | Multiple reasons for the most recent BNPL financing choice and one most-important reason. Analyze only respondents routed to these questions. |
| Optional BNPL context | `BNPL6_a`–`BNPL6_g`, `BNPL3`, `BNPL3A`, `BNPL1A` | Product categories and reported late-payment/fee experiences. These are descriptive context, not measures of causation or creditworthiness. |

### Segments and adjustment variables

| Concept | Variables | Planned use |
| --- | --- | --- |
| Age | `ppagecat` (seven categories); `ppage` only for optional sensitivity specification | Primary display segmentation uses supplied categories to preserve sample sizes. |
| Household income | `ppinc7` | Seven supplied income bands; may combine adjacent bands only if unweighted cell counts or precision require it, with the decision documented. |
| Financial context | `INF4`, `I20`, `I21_a`, `I21_b` | RQ3 explanatory/adjustment variables. These are contemporaneous self-reports and should not be interpreted as prior causes. |
| Controls | `ppemploy`, `ppeducat`, `ppreg4` | Candidate covariates for the RQ3 adjusted model, selected before estimating results. |
| Weight | `weight` | Default for all 2025 single-year percentages, models, and subgroup comparisons. `weight_pop` will be used only for population-total estimates. |
| Identifier | `shedid` | Deduplication and traceability only; never displayed or distributed in derived public outputs. |

## Statistical approach

1. Use `weight` for the cross-sectional 2025 analysis. The codebook identifies this as the main qualified-respondent weight scaled to sample size; it is the weight used in the Federal Reserve's 2025 published statistics. Do not use `panel_weight` unless the project changes to a 2024–2025 recontact-panel design.
2. Report both unweighted eligible (n) and weighted percentages for every result. For routed items, the denominator is the eligible, non-missing analytic population—not all respondents.
3. Quantify uncertainty with 95% confidence intervals. Before implementation, verify whether the public files contain enough design information for full complex-survey variance estimation. If they do not, label intervals and tests as approximate and use robust/sensitivity methods rather than claiming full design-based inference.
4. For RQ3, an optional pre-specified, weighted logistic model for `INF3_e` can report adjusted odds ratios and predicted probabilities with diagnostics. Treat it as associational. Detailed specifications and eligibility rules are in `analysis_design.md`.
5. Keep a reproducible analytic dataset limited to documented variables and derived, labeled fields. Preserve `public2025.csv` unchanged and never overwrite it.
6. Suppress or qualify sparse weighted/unweighted estimates according to a documented rule established in the quality-assessment phase.

## Data quality and provenance plan

The codebook reports 12,934 respondents for the main 2025 sample and zero missing values for the core cross-sectional weight, `INF4`, `INF3_a`–`INF3_f`, `BNPL1`, `ppagecat`, and `ppinc7`. This is a codebook-based preliminary assessment, not yet a pipeline validation.

The cleaning and quality report will verify:

- file checksum, source URL, version/date, encoding, row count, column count, and unique `shedid` count;
- every selected variable's labels, valid values, missingness, routing/skip logic, and imputation flags (`*_iflag` where present);
- weight distribution and nonpositive/missing weights;
- consistency of routed BNPL follow-ups with `BNPL1`;
- unweighted cell counts for all requested cuts; and
- a machine-readable data dictionary for selected variables and all derived fields.

No imputations will be invented. System missing values caused by routing will remain missing and will be handled through explicitly defined eligibility rules. Any supplied/imputed values indicated by the public file's flags will be described and included/excluded only after the codebook review is completed.

## Limitations and interpretation

- The project is a one-year cross-section, so it cannot identify individual behavior changes over time or causal effects of inflation.
- Price changes, financial well-being, and purchasing actions are self-reported; recall, perception, and social-desirability effects are possible.
- The public-use file omits most detailed geography and free-text variables, limiting local-market and qualitative analysis.
- Published weights improve representativeness on observed calibration dimensions but do not eliminate all coverage, nonresponse, measurement, or model error.
- Income is banded, not continuous; conclusions should use the published bands and avoid artificial precision.
- BNPL follow-up questions apply only to BNPL users, and related fee/late-payment items may have additional routing. They cannot represent all U.S. adults without clearly stated denominators.
- The project will avoid ranking demographic groups as inherently more or less price-sensitive; observed differences will be contextualized and reported with uncertainty.

## Source and citation

Primary source: Board of Governors of the Federal Reserve System, *Survey of Household Economics and Decisionmaking* [dataset] (2026), 2025 public-use data and codebook. The project's README will link the official data page and retain the source citation requested in the codebook.
