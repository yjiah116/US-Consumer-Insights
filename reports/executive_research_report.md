# U.S. Consumer Insights: Purchasing Behavior Under Price Pressure

**Yukari “Jiah” Teranishi**  
Independent research | Prepared December 28, 2026

## Executive summary

This research examines how U.S. adults responded to higher prices and what those responses may suggest for a retailer's next research decisions. Weighted survey estimates show that 62.2% switched to cheaper products, 59.7% used less or stopped using products, and 45.6% delayed a major purchase because of price increases.

I became interested in these questions after living in Arkansas and moving to Northern Virginia in 2022. My marketing studies at George Mason University and graduate work in business analytics at The George Washington University shaped my interest in connecting consumer behavior with quantitative evidence. My experience motivates the research; the survey does not measure my individual circumstances or a specific retailer's customers.

Purchase-delay rates differed by age. The gap between adults ages 35–44 and those ages 75+ was smaller after model standardization, while the income comparison changed direction across model specifications. These findings support research into value discovery, major-purchase journeys, and clear payment terms. They do not establish the effect of a marketing action or describe a particular retailer's customers.

## Research snapshot

| Item | Description |
| --- | --- |
| Population | U.S. adults represented in the 2025 SHED |
| Fieldwork | October 17–28, 2025; Ipsos KnowledgePanel |
| Final sample | 12,934 respondents |
| Data and weights | Federal Reserve official Stata file; cross-sectional survey weight |
| Benchmark check | Five published Federal Reserve estimates matched at whole-percent rounding |

## Responses to higher prices

![Weighted responses to higher prices](consumer_insights/price_responses.png)

Among all 12,934 adults, 62.2% reported switching to cheaper products and 59.7% reported using less or stopping use because of higher prices. These were separate yes/no items; respondents could report more than one action. A retailer could test whether shoppers can find comparable lower-priced products and understand unit prices. The survey does not measure the effect of a specific page, product, or message. The [NIST unit pricing guide](https://doi.org/10.6028/NIST.SP.1181e2025) provides useful context for designing that research.

In earlier SHED surveys, the weighted share reporting reduced or discontinued use was 66.3% in 2022, 61.0% in 2023, and 61.3% in 2024. Past-year BNPL use was 12.1%, 13.6%, and 14.7% in those years, compared with 16.5% in 2025. Annual samples may overlap, and these comparisons do not establish statistical significance or individual change. [Historical results and annual denominators](research_extension/historical_context_report.md).

## Economic context

From January 2022 to November 2026, the all-items CPI-U increased 19.5% within the U.S. city average and 18.6% within the Washington-Arlington-Alexandria metropolitan area. These are within-area price changes, not comparisons of which area costs more. For 2025, BEA's relative price-level index was 86.1 for Arkansas, 99.3 for Virginia, and 107.7 for the multi-state Washington metro, with the U.S. equal to 100. The metro overlaps Virginia and is not Northern Virginia alone. October 2025 national CPI data were unavailable and were not filled in. [Sources and limitations](research_extension/historical_context_report.md).

## Major-purchase postponement

![Major-purchase delay by age](consumer_insights/delay_by_age.png)

Overall, 45.6% reported delaying a major purchase because of higher prices. There were 5,778 yes responses among 12,934 valid responses and no released missing values for this item. The weighted rate was 55.2% among adults ages 35–44 and 24.9% among those ages 75+. Interviews with recent shoppers could help identify barriers in a particular category; age alone does not explain the difference.

## What the model comparison adds

The full model-standardized estimates were 50.6% for ages 35–44 and 33.7% for ages 75+. Subtracting displayed rounded values gives an observed gap of 30.3 percentage points and a standardized gap of 16.9 points. When differences are calculated from the unrounded estimates and then rounded, the gaps are 30.4 and 17.0 points. Standardization compares modeled estimates over the same weighted covariate distribution. It does not establish that age caused the difference.

For household income of $150,000 or more versus under $10,000, standardized estimates changed from 35.6% versus 48.0% in the model with economic context to 44.4% versus 36.6% after adding current financial circumstances. The direction change shows that the income comparison depends on model specification; it does not estimate the effect of changing income.

In diagnostic models using the same sample, adding emergency-fund status alone narrowed the high-minus-low income contrast from −12.4 to −6.7 percentage points; adding self-assessed financial well-being alone changed it to +7.4 points. These variables are related, and the comparisons do not establish a cause of the reversal. Exact matching of six observed covariate categories across the two income groups was limited, so standardization may rely on weakly supported combinations. [Income diagnostic](research_extension/income_diagnostic_report.md).

Across displayed age and income estimates, excluding the 52 imputed purchase-delay responses changed standardized estimates by at most 0.24 points. Excluding the top 1% of observations by approximate Cook distance changed them by up to 3.21 points. These are defined stress tests, not tests of statistical significance; the latter also changes the analyzed population.

## BNPL and payment choices

An estimated 16.5% of all adults reported using BNPL in the previous year. Among the 2,004 past-year users, 86.8% cited spreading payments and 58.7% cited it as the only way to afford a purchase; respondents could select multiple reasons. For the most-important-reason item, 1,935 users had a valid recorded value and 69 had no recorded value. Some values may be automatically populated under questionnaire routing; the reason for the 69 missing values is unknown.

Payment research should test whether customers understand schedules, fees, and alternatives without targeting financial vulnerability. The [CFPB BNPL explainer](https://www.consumerfinance.gov/ask-cfpb/what-is-a-buy-now-pay-later-bnpl-loan-en-2119/) describes payment and fee considerations.

## Business research priorities

1. Observe whether shoppers can find lower-priced alternatives and compare unit prices; test a clearer presentation against the existing experience.
2. Interview people who considered major purchases, then test whether itemized total-cost information improves comprehension.
3. Test understanding of BNPL payment timing and fees; monitor customer complaints and payment outcomes if available.
4. Agree on samples, decision thresholds, and guardrails before testing. No commercial benefit is assumed.

The [business decision framework](business_decision_framework.md) describes the proposed studies. Federal Reserve national benchmarks are previously published; this project's original work includes subgroup and model comparisons, sensitivity checks, and the business research framework.

| Finding | Business question and proposed validation | Primary measure and risk |
| --- | --- | --- |
| 62.2% switched to cheaper products. | Can shoppers find suitable lower-priced products? Compare current and revised product discovery with category shoppers. | Successful discovery; monitor satisfaction, accessibility, margin, and product mix. A national survey does not establish a retailer's page-level effect. |
| 45.6% postponed a major purchase. | What prevents shoppers from completing a high-ticket journey? Interview recent purchasers and non-purchasers, then test clear total-cost information. | Correct total-cost comprehension; monitor journey completion, returns, and recruitment bias. The survey does not identify a specific barrier. |
| 86.8% of BNPL users cited spreading payments. | Are schedules and fees understood? Test comprehension of provider-specific terms before changing payment communication. | Accurate understanding of payment timing and fees; monitor complaints and missed payments where available. Avoid targeting customers based on assumed financial vulnerability. |

Each proposal needs retailer-specific customers, category or payment terms, agreed decision thresholds, and a prespecified research design. No proposed test has been run.

## Methodology and limitations

The survey is cross-sectional and self-reported. Weights do not remove all selection or measurement bias. Available public design information was insufficient for fully design-adjusted model uncertainty, so differences should not be interpreted as statistically significant. The sample does not represent a particular retailer's customers. See the [technical appendix](technical_methodology_appendix.md), [benchmark table](consumer_insights/benchmarks.csv), [survey description](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-description.htm), and [official data page](https://www.federalreserve.gov/consumerscommunities/shed_data.htm).
