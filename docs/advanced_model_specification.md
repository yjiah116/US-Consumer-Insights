# Purchase-delay association model specification

## Target, eligibility and variables

The outcome is `INF3_e`: respondent reported delaying a major purchase because of price increases in the previous 12 months (1=yes, 0=no). The 2025 questionnaire asks all respondents; see the [Federal Reserve codebook](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf) PDF p. 81 and [questionnaire](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm). The source is the checksum-verified official Stata file. The script verifies all model-variable codes, positive cross-sectional weights, unique respondents, and records complete-case exclusions.

| Model | Variables and justification | Reference groups |
| --- | --- | --- |
| 1: Demographics | `ppagecat` (age) and `ppeducat` (education) describe life-stage and educational composition. | Age 18–24; no high school diploma or GED. |
| 2: Economic and household | Model 1 plus `ppinc7` (household income), `ppemploy` (employment), `L0_b` (child under 18 living in household). These describe household resources and context. | Income under $10,000; full-time employment; no child under 18 in household. |
| 3: Financial circumstances | Model 2 plus `EF1` (three-month emergency savings) and `B2` (self-assessed financial situation). They describe current financial circumstances and resilience; they are contemporaneous with the outcome. | No three-month emergency fund; finding it difficult to get by. |

See codebook PDF pp. 3 (`L0_b`), 5 (`B2`), 81 (`INF3_e`), 82 (`EF1`), 98 (`ppagecat`, `ppeducat`), 99 (`ppemploy`), 100 (`ppinc7`). Values for the binary household and emergency-fund fields are 0=no, 1=yes; the other categorical coding is retained from the source. `EF1` asks about funds set aside for three months of expenses, not an independently verified balance. The demographic profile variables were collected separately by Ipsos. Income is a band, not a continuous dollar amount.

We do not include `INF4`, spending changes, borrowing, or other price-response actions because they may overlap conceptually with financial circumstances or be consequences of the same episode. No predictors were selected by p-value. Model 3 is not a causal adjustment set; current financial condition and savings could themselves be affected by earlier economic or purchasing experiences. Associations can shift with conditioning on contemporaneous variables.

## Weighting and interpretation

Each model is a binomial-logit generalized linear model with the official sample-scaled 2025 cross-sectional `weight` passed as `freq_weights`. Its coefficients maximize the weighted Bernoulli log-likelihood, i.e. solve a weighted score equation. These are survey-weighted association estimates, not a complete survey design analysis. `freq_weights` are a computational mechanism, not literal counts of replicated respondents; only actual unweighted n is reported as sample size. Strata, PSUs and replicate weights were not identified in the public file. Conventional GLM standard errors, p-values, and intervals are intentionally omitted and no inference or statistical significance is claimed. Weighted standardization averages model predictions over the weighted covariate distribution after assigning the same category to each record; these are model-based contrasts, not causal effects of changing age or income, and can extrapolate into weakly supported covariate combinations.

## Diagnostics and sensitivity

Report model convergence, valid observations and exclusions, reference categories, observed category counts, unweighted dummy-variable VIF, extreme predictions, approximate GLM leverage and Cook distance. Influence diagnostics are exploratory under the working weighted GLM, not survey-design diagnostics. Compare the full model with unweighted fitting, excluding outcome imputation flags, excluding all available flags for the survey-derived outcome and covariates (`INF3_e`, `L0_b`, `EF1`, `B2`), removing the largest 1% of approximate Cook distances, and collapsing income into four adjacent bands. The latter changes the standardization question; report age comparisons only from it. Data-driven deletion is diagnostic, not a new preferred population estimate. Profile-variable imputation flags may not be available and cannot be addressed by this check. The released model fields have no missing values; a separate complete-case versus imputation comparison is therefore not identifiable from the released values. The main model retains official imputations.

No age-by-income interaction is specified: the 49-cell breakdown and higher-dimensional covariate combinations reduce interpretability and support, and there is no pre-specified client hypothesis sufficient to justify that complexity. Review joint cell sizes and uncertainty before any future interaction. No predictive claim or train/test exercise is made.
