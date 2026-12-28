# Why the income comparison changes across model specifications

This diagnostic examines the existing 2025 SHED purchase-delay outcome. It does not establish why any individual delayed a purchase or identify a causal mechanism. All four models use the same 12,934 respondents, the Federal Reserve cross-sectional weight and predictions standardized over the same weighted full sample. Income groups are household income under $10,000 and $150,000 or more. Model-standardized percentages are associations, not effects of changing income.

## Sequential model comparisons

| Specification | Under $10,000 | $150,000 or more | High minus low |
| --- | ---: | ---: | ---: |
| M2: age, education, income, employment and child in household | 48.0% | 35.6% | −12.4 pp |
| M2 plus three-month emergency funds | 44.3% | 37.6% | −6.7 pp |
| M2 plus self-assessed financial well-being | 36.8% | 44.2% | +7.4 pp |
| M3: M2 plus both financial measures | 36.6% | 44.4% | +7.8 pp |

The two intermediate specifications add one variable group to the same M2 baseline. Adding reported emergency funds alone narrows the contrast without reversing it; adding financial well-being alone changes its direction. The two additions are correlated and their effects are not additive. This is a comparison of model specifications, not a decomposition of causes or a measure of the importance of an individual variable. See [model block results](income_model_blocks.csv).

## Differences in the groups being compared

The lowest income group contains 472 respondents and the highest contains 3,634, unweighted. Within the lower group, 13.0% reported having three months of emergency funds, compared with 74.2% in the higher group. A weighted 65.6% of the lower group reported “finding it difficult to get by” or “just getting by,” compared with 9.1% of the higher group. These are descriptive within-group distributions; the conditions are measured at the same time as purchase delay. Counts and other distributions are in [income group distributions](income_group_distributions.csv); small cells and complementary cells are suppressed.

Differences in reported financial well-being are consistent with the model being sensitive to whether that measure is included. They do not prove why the income comparison reverses. Financial well-being could reflect prior experiences, unmet needs or other unmeasured factors; conditioning on it may also change the question being asked. Other possible explanations include model form, correlated covariates, measurement, omitted factors and unequal support.

## Support and sensitivity

As a descriptive check, the analysis asked whether each respondent in either extreme income group shared the exact observed combination of age category, education, employment, child-in-household status, emergency-fund status and financial well-being with at least one respondent in the other extreme group. This was true for 25.6% of the weighted lower-income group and 16.0% of the weighted higher-income group. The numbers depend on the observed sample, group size and the granularity of these six categories. They do **not** measure population overlap, prove a positivity violation, or establish whether any particular prediction is valid. They do show that many exact profiles lack a match in the other observed group, so model standardization deserves caution. [Profile-overlap summary](income_profile_overlap.csv).

| Existing M3 sensitivity scenario | High minus low income |
| --- | ---: |
| Main weighted | +7.8 pp |
| Unweighted model and standardization | +7.2 pp |
| Exclude imputed outcome records | +8.1 pp |
| Exclude records flagged on selected survey variables | +7.9 pp |
| Exclude top 1% approximate Cook distance | +11.6 pp |

These scenarios are not statistical significance tests. The unweighted scenario changes both fitting and standardization weights; exclusions also change the analyzed and standardization populations. Cook distance is a working-model diagnostic, not a complex-survey diagnostic. Profile-variable imputation flags were not established. [Sensitivity table](income_contrast_sensitivity.csv); [existing model specification](../../docs/advanced_model_specification.md).

## Business interpretation and limits

A retailer should not assume that an income band alone determines sensitivity to prices or assign marketing messages based on this model as if it established an income effect. A useful next step is to interview diverse customers about purchase barriers and test specific value or product-information messages against a prespecified comparison, measuring comprehension and customer experience alongside margin and fairness. SHED does not measure that retailer's product quality, customer retention, costs or profitability.

The survey is cross-sectional and self-reported. The financial measures and outcome are contemporaneous; the public data did not provide established strata, clusters or replicate weights for full design-adjusted model uncertainty. Sparse combinations, model choice, and unmeasured variables limit interpretation. No claim of a definitive explanation or causal relationship is made.
