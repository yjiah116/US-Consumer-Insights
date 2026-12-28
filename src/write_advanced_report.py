"""Generate the advanced report from reproducible model outputs."""
import json
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/advanced_analysis'
d=json.loads((OUT/'diagnostics.json').read_text(encoding='utf-8'))
p=pd.read_csv(OUT/'adjusted_probabilities.csv')
s=pd.read_csv(OUT/'sensitivity.csv')
c=pd.read_csv(OUT/'model_coefficients.csv')
base=s[s.scenario=='Main weighted'].set_index(['variable','code']).adjusted_percent

def adjusted(model,var,code):
    return p[(p.model==model)&(p.variable==var)&(p.code==code)].adjusted_percent.iloc[0]

def sensitivity_max(scenario,var=None):
    x=s[s.scenario==scenario]
    if var: x=x[x.variable==var]
    return (x.set_index(['variable','code']).adjusted_percent-base).abs().max()

model='M3 financial circumstances'
main=p[p.model==model]
rows='\n'.join(f'| {r.variable} | {r.category} | {r.adjusted_percent:.1f}% | {r.difference_vs_reference_pp:+.1f} pp |' for r in main.itertuples())
b2=c[(c.model==model)&c.term.str.contains('C\\(B2')]
or_comfort=b2[b2.term.str.contains('T.4',regex=False)].odds_ratio.iloc[0]

report=f'''# Advanced Consumer Insights: Purchase-Delay Associations

## Executive summary

The three weighted logistic models converged using {d['complete_cases']:,} respondents. In Model 3, the model-standardized probability of reporting a price-related major-purchase delay was {adjusted(model,'ppagecat',3):.1f}% for ages 35–44 and {adjusted(model,'ppagecat',7):.1f}% for ages 75+, averaged over the same weighted covariate distribution. The corresponding raw weighted rates were 55.2% and 24.9%. The adjusted age contrast is narrower but remains visible as a descriptive association; uncertainty has not been quantified with the full survey design.

Income comparisons are more specification-sensitive. For income $150,000 or more versus under $10,000, Model 2 standardized probabilities are {adjusted('M2 economic and household','ppinc7',7):.1f}% versus {adjusted('M2 economic and household','ppinc7',1):.1f}%; Model 3 values are {adjusted(model,'ppinc7',7):.1f}% versus {adjusted(model,'ppinc7',1):.1f}%. Adding concurrent financial-circumstance measures changes the direction of this model-based comparison. These numbers are not causal estimates, predictions for a particular person, or a basis for demographic targeting.

## Objective and model design

The research asks which characteristics are associated with `INF3_e`: delaying a major purchase in response to higher prices in the past year. The data are the Federal Reserve's 2025 SHED, collected through Ipsos KnowledgePanel; no client commissioning or partnership is implied. Model 1 contains age and education. Model 2 adds household income, employment and living with a child under 18. Model 3 adds an emergency-fund indicator and self-assessed financial well-being. The [model specification](../../docs/advanced_model_specification.md) lists source questions, coding, references and the rationale. No predictors were selected by statistical significance. No interaction was fitted because the smallest age-by-income cell contains only {d['minimum_age_income_cell_n']} respondents and no sufficiently specific prior business hypothesis justified the added complexity.

Each binomial-logit model uses Federal Reserve `weight` as a likelihood/score weight through `freq_weights`. The weights are not literal respondents. All three models use {d['complete_cases']:,} actual respondents; {d['excluded_missing']} released records were excluded for missing model values. The source includes {d['outcome_imputed_included']} imputed outcome responses, retained in the main specification. Official imputation flags for survey-derived model inputs were also assessed. No separate alternative missing-data method is estimable from the fully populated released fields; the flag-exclusion checks address supplied imputations, not unknown missingness in prior panel profiles.

## Adjusted probabilities and contrasts

Model 3 predictions are standardized over the weighted full-sample covariate distribution, setting one category at a time. Contrasts are average discrete probability differences against the listed reference group. The comparison is model-based, may rely on covariate combinations with limited support, and must not be read as changing a person's age, income or outcome. It is not an individual forecast.

| Variable | Category | Adjusted probability | Difference vs reference |
| --- | --- | ---: | ---: |
{rows}

All coefficients and odds ratios, including references implied by the formula, are in `model_coefficients.csv`. For example, the Model 3 odds ratio for living comfortably relative to finding it difficult to get by is {or_comfort:.2f}, conditional on other modeled fields. Both measures are contemporaneous; this association cannot establish whether financial well-being caused or followed purchasing behavior. Odds ratios are not percentage-point changes or risk ratios.

## Diagnostics and robustness

All models converged. The Model 3 fitted probabilities ranged from {d['min_predicted']:.3f} to {d['max_predicted']:.3f}; {d['predicted_below_0_05']} were below 0.05 and {d['predicted_above_0_95']} exceeded 0.95. The smallest single predictor category had {d['minimum_observed_predictor_level_count']} observations, although the smallest age-income joint cell had {d['minimum_age_income_cell_n']}; joint support is therefore uneven. The largest ordinary dummy-variable VIF was {d['max_vif']:.2f}; VIF depends on reference coding and does not alone establish harmful collinearity. Categorical coefficients should be interpreted cautiously.

Approximate working-model Cook distance exceeded 4/n for {d['cooks_over_4_over_n']} observations; the maximum was {d['max_cooks_distance']:.5f}. These are diagnostic flags, not grounds for automatic deletion. Refit after excluding the top {d['sensitivity_top_cook_removed']} distances as a stress test: the largest change in an age or income standardized probability was {sensitivity_max('Exclude top 1% Cook distance'):.2f} percentage points. Influence statistics and this threshold are not complex-survey diagnostics. The removed-sample target population also changes, so the difference combines coefficient and standardization changes.

Relative to the main weighted results, the largest change in displayed age or income standardized probabilities was {sensitivity_max('Unweighted'):.2f} points for the unweighted model, {sensitivity_max('Exclude imputed outcome'):.2f} points after excluding the 52 outcome-imputed records, and {sensitivity_max('Exclude flagged survey inputs'):.2f} points after excluding all flagged outcome/household/EF1/B2 records (n={d['exclude_any_flagged_n']:,}). Collapsing income into four adjacent bands changed an age standardized probability by at most {sensitivity_max('Collapsed income','ppagecat'):.2f} points. The unweighted check changes both model weights and the standardization population. These scenarios do not supply confidence intervals and small changes must not be treated as evidence of statistical significance. Full scenario results are in `sensitivity.csv`.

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
'''
(OUT/'advanced_report.md').write_text(report,encoding='utf-8')
diagnostics=f"""# Model diagnostic report

Source n: {d['source_rows']:,}; complete cases: {d['complete_cases']:,}; exclusions: {d['excluded_missing']}. All three models converged. Model 3 prediction range: {d['min_predicted']:.4f}–{d['max_predicted']:.4f}; no predictions outside 0.05–0.95. Maximum VIF: {d['max_vif']:.2f}; minimum single-category n: {d['minimum_observed_predictor_level_count']}; minimum age–income cell n: {d['minimum_age_income_cell_n']}. Approximate working-model Cook distance flags above 4/n: {d['cooks_over_4_over_n']}; these are not design-based inference. Model and influence limitations are explained in `advanced_report.md` and `docs/advanced_model_specification.md`.
"""
(OUT/'diagnostic_report.md').write_text(diagnostics,encoding='utf-8')
sensitivity=f"""# Sensitivity analysis report

Maximum absolute standardized-probability changes versus the main weighted model: unweighted {sensitivity_max('Unweighted'):.2f} pp; exclude outcome imputations {sensitivity_max('Exclude imputed outcome'):.2f} pp; exclude all available flagged survey inputs {sensitivity_max('Exclude flagged survey inputs'):.2f} pp; exclude top 1% Cook distance {sensitivity_max('Exclude top 1% Cook distance'):.2f} pp. Collapsing income changes an age probability by at most {sensitivity_max('Collapsed income','ppagecat'):.2f} pp. Comparison is descriptive: some scenarios change the standardization population, and no design-based uncertainty is available. See `sensitivity.csv` and `advanced_report.md` for interpretation.
"""
(OUT/'sensitivity_report.md').write_text(sensitivity,encoding='utf-8')
print('Advanced report, diagnostic report, and sensitivity report created.')
