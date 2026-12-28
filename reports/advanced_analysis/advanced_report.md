# Advanced Consumer Insights: Purchase-Delay Associations

## Executive summary

The three weighted logistic models converged using 12,934 respondents. In Model 3, the model-standardized probability of reporting a price-related major-purchase delay was 50.6% for ages 35–44 and 33.7% for ages 75+, averaged over the same weighted covariate distribution. The corresponding raw weighted rates were 55.2% and 24.9%. The adjusted age contrast is narrower but remains visible as a descriptive association; uncertainty has not been quantified with the full survey design.

Income comparisons are more specification-sensitive. For income $150,000 or more versus under $10,000, Model 2 standardized probabilities are 35.6% versus 48.0%; Model 3 values are 44.4% versus 36.6%. Adding concurrent financial-circumstance measures changes the direction of this model-based comparison. These numbers are not causal estimates, predictions for a particular person, or a basis for demographic targeting.

## Objective and model design

The research asks which characteristics are associated with `INF3_e`: delaying a major purchase in response to higher prices in the past year. The data are the Federal Reserve's 2025 SHED, collected through Ipsos KnowledgePanel; no client commissioning or partnership is implied. Model 1 contains age and education. Model 2 adds household income, employment and living with a child under 18. Model 3 adds an emergency-fund indicator and self-assessed financial well-being. The [model specification](../../docs/advanced_model_specification.md) lists source questions, coding, references and the rationale. No predictors were selected by statistical significance. No interaction was fitted because the smallest age-by-income cell contains only 12 respondents and no sufficiently specific prior business hypothesis justified the added complexity.

Each binomial-logit model uses Federal Reserve `weight` as a likelihood/score weight through `freq_weights`. The weights are not literal respondents. All three models use 12,934 actual respondents; 0 released records were excluded for missing model values. The source includes 52 imputed outcome responses, retained in the main specification. Official imputation flags for survey-derived model inputs were also assessed. No separate alternative missing-data method is estimable from the fully populated released fields; the flag-exclusion checks address supplied imputations, not unknown missingness in prior panel profiles.

## Adjusted probabilities and contrasts

Model 3 predictions are standardized over the weighted full-sample covariate distribution, setting one category at a time. Contrasts are average discrete probability differences against the listed reference group. The comparison is model-based, may rely on covariate combinations with limited support, and must not be read as changing a person's age, income or outcome. It is not an individual forecast.

| Variable | Category | Adjusted probability | Difference vs reference |
| --- | --- | ---: | ---: |
| ppagecat | 18–24 | 46.3% | +0.0 pp |
| ppagecat | 25–34 | 47.2% | +1.0 pp |
| ppagecat | 35–44 | 50.6% | +4.4 pp |
| ppagecat | 45–54 | 49.8% | +3.5 pp |
| ppagecat | 55–64 | 45.0% | -1.3 pp |
| ppagecat | 65–74 | 38.9% | -7.4 pp |
| ppagecat | 75+ | 33.7% | -12.6 pp |
| ppinc7 | Under $10,000 | 36.6% | +0.0 pp |
| ppinc7 | $10,000–$24,999 | 43.8% | +7.3 pp |
| ppinc7 | $25,000–$49,999 | 48.9% | +12.4 pp |
| ppinc7 | $50,000–$74,999 | 44.2% | +7.7 pp |
| ppinc7 | $75,000–$99,999 | 47.9% | +11.3 pp |
| ppinc7 | $100,000–$149,999 | 47.0% | +10.4 pp |
| ppinc7 | $150,000 or more | 44.4% | +7.8 pp |

All coefficients and odds ratios, including references implied by the formula, are in `model_coefficients.csv`. For example, the Model 3 odds ratio for living comfortably relative to finding it difficult to get by is 0.10, conditional on other modeled fields. Both measures are contemporaneous; this association cannot establish whether financial well-being caused or followed purchasing behavior. Odds ratios are not percentage-point changes or risk ratios.

## Diagnostics and robustness

All models converged. The Model 3 fitted probabilities ranged from 0.085 to 0.859; 0 were below 0.05 and 0 exceeded 0.95. The smallest single predictor category had 472 observations, although the smallest age-income joint cell had 12; joint support is therefore uneven. The largest ordinary dummy-variable VIF was 7.92; VIF depends on reference coding and does not alone establish harmful collinearity. Categorical coefficients should be interpreted cautiously.

Approximate working-model Cook distance exceeded 4/n for 374 observations; the maximum was 0.00107. These are diagnostic flags, not grounds for automatic deletion. Refit after excluding the top 129 distances as a stress test: the largest change in an age or income standardized probability was 3.21 percentage points. Influence statistics and this threshold are not complex-survey diagnostics. The removed-sample target population also changes, so the difference combines coefficient and standardization changes.

Relative to the main weighted results, the largest change in displayed age or income standardized probabilities was 1.70 points for the unweighted model, 0.24 points after excluding the 52 outcome-imputed records, and 0.40 points after excluding all flagged outcome/household/EF1/B2 records (n=12,667). Collapsing income into four adjacent bands changed an age standardized probability by at most 0.11 points. The unweighted check changes both model weights and the standardization population. These scenarios do not supply confidence intervals and small changes must not be treated as evidence of statistical significance. Full scenario results are in `sensitivity.csv`.

## Evidence-to-action framework

| Observed association | Insight and stakeholder | Potential decision and test | KPI | Limitations and risks |
| --- | --- | --- | --- | --- |
| Adjusted age pattern remains visible, but is narrower than raw differences. | Consumer insights and retail strategy can investigate purchase timing and decision friction. | Interview a diverse customer sample and test clarity of high-ticket product information. | Purchase-journey completion and customer-reported comprehension. | Age is not an intervention or customer targeting mandate; actual company customers may differ. |
| Income comparisons change direction between model specifications. | Marketing managers should not treat a simple income ranking as stable evidence of price response. | Research category-level needs and evaluate value messaging in a randomized customer experiment. | Comprehension, conversion and margin measured in the experiment. | Conditioning on current finances may change the association; no causal income effect is established. |
| Current financial well-being is associated with reported delay (Model 3 coefficient table). | Product and customer-experience managers can investigate whether total costs and choices are clear. | Test accessible product information and price transparency with participants across circumstances. | Understanding, satisfaction, complaints and purchase completion. | Self-reported well-being is contemporaneous; avoid targeting financial vulnerability or promoting harmful credit. |

Each proposed action is a research hypothesis, not a claim that revenue or conversion will increase. No rule-based or statistical segments were fitted; see [segmentation assessment](../../docs/segmentation_assessment.md).

## Inference limitations and reproducibility

The SHED is cross-sectional and self-reported. Weights improve alignment with observed population characteristics but do not eliminate nonresponse, measurement, coverage or selection bias. Relevant survey strata, clusters and replicate weights were not identified in the public file. Consequently no conventional GLM p-values, confidence intervals or standard errors are presented as design-adjusted; no formal significance conclusions are made. The Federal Reserve's overall design effect is not substituted for a subgroup- or model-specific variance estimate. Income categories are broad and contemporaneous financial covariates can lead to overadjustment or reverse-direction interpretation.

Run `python src/model_purchase_delay.py`, `python src/write_advanced_report.py`, then `python -m unittest discover -s tests -p test_advanced_analysis.py -v`. Source checksums, coding, equations and sensitivity methods are in the model script and specification. See `diagnostics.json`, `vif.csv`, `model_coefficients.csv`, `adjusted_probabilities.csv`, `sensitivity.csv`, and interactive figures in this directory. The official source files are preserved.
