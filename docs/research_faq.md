# Research FAQ

This FAQ explains an independent research project. Federal Reserve data were collected by Ipsos; neither organization commissioned or endorsed this work. Customer interviews, the follow-up survey, and business experiments are proposed, not completed.

## Research motivation and design

### 1. Why did you choose this research topic?

I wanted to understand how people adjust their purchases when prices rise. I have been interested in product development since high school, and moving from Arkansas to Northern Virginia in 2022 made differences in living costs and everyday prices especially relevant to me. I wanted to explore price alongside quality, convenience, and brand, while recognizing that SHED cannot measure all of those trade-offs. [Research reflection](../reports/research_reflection.md)

### 2. How does your background relate to this research?

Marketing gave me questions about consumer preferences and product choices; business analytics helped me frame those questions around data and methods. I studied marketing at George Mason University and pursued an M.S. in Business Analytics at The George Washington University to strengthen my quantitative skills. This project brings those interests together in independent research.

### 3. Why did you select SHED?

SHED is an official national survey with documented questions, demographic information, and survey weights. Its 2025 data include reported responses to rising prices, major-purchase delays, and Buy Now, Pay Later (BNPL) use. It was a useful fit for the questions, although it is self-reported and does not describe any particular retailer's customers. [Methodology](methodology_and_risks.md)

### 4. Why include historical SHED, CPI, and regional price information?

They put the 2025 findings in context without treating different measures as interchangeable. The 2022–2024 SHED releases provide earlier survey estimates; CPI describes price changes over time, while BEA regional price parities compare price levels across places in one year. The Washington metropolitan area covers multiple jurisdictions and is not identical to Northern Virginia. These sources are not linked to individual survey respondents. [Historical context](../reports/research_extension/historical_context_report.md)

## Methodology and data quality

### 5. Why did you use survey weights?

Weights make the estimates better reflect the survey's target population than an unweighted count alone. Each year uses its own Federal Reserve cross-sectional weight; for example, the 2025 purchase-delay estimate is 45.6% weighted. Weighting does not eliminate nonresponse, coverage, or measurement bias, and it does not by itself provide full complex-survey uncertainty estimates. [Survey methodology](methodology_and_risks.md)

### 6. How did you handle the CSV data quality issue?

The analysis uses the official Stata file after CSV quoting and alignment problems prevented reliable parsing. The original sources were preserved, and the Stata conversion, metadata, identifiers, weights, and selected variables were validated. I did not assume the problematic CSV was equivalent to the Stata file or repair records without evidence. [CSV investigation](csv_investigation.md); [Stata validation](stata_validation.md)

### 7. How did you verify the findings?

The project checked source checksums, question definitions, valid response codes, denominators, and weights, then compared selected results with Federal Reserve publications. Five original 2025 benchmarks and 16 historical comparisons match the published whole-percent values. Reproducibility checks regenerated outputs, and automated tests cover calculations and publication boundaries; these checks do not validate every possible survey variable. [Benchmarks](benchmarks.md); [reproducibility review](reproducibility_review.md)

### 8. Why logistic regression?

The outcome is binary: whether a respondent reported delaying a major purchase because of rising prices. Logistic regression provides an interpretable way to examine how modeled associations differ when demographic and financial variables are included. The model is explanatory and cross-sectional; it does not establish causation or provide fully design-adjusted uncertainty. [Model specification](advanced_model_specification.md)

### 9. Why report standardized probabilities as well as coefficients?

Probabilities put comparisons on a scale that business readers can understand. The model predicts outcomes under specified group values and averages them over the same weighted sample, making comparisons easier to read than coefficients alone. These are model-dependent associations, not predictions of what would happen if a person's age or income changed. [Advanced report](../reports/advanced_analysis/advanced_report.md)

### 10. Why did the income comparison reverse?

The diagnostic shows that the comparison is sensitive to which financial circumstances are included, but it cannot identify a definitive cause. The high-minus-low income contrast was −12.4 percentage points in M2, −6.7 after adding emergency funds alone, and +7.4 after adding self-assessed financial well-being alone. These measures are correlated and contemporaneous; model form, limited overlap, and unmeasured factors are other possible explanations. [Income diagnostic](../reports/research_extension/income_diagnostic_report.md)

### 11. How did you assess comparability across survey years?

The analysis reviewed official question wording, response codes, target populations, annual weights, and published comparisons for the four selected measures. All 16 year-and-measure estimates match published whole-percent benchmarks, and excluding officially imputed responses changes each estimate by at most 0.07 percentage points. The 2022 wording for one item differs slightly, and a complete review of question order and surrounding context remains outstanding. Repeated cross-sections can include some of the same panel members; no significance test or individual change is claimed. [Extension methodology](extension_methodology.md)

### 12. Why did you decide not to perform clustering?

The existing weighted descriptions answered the immediate business questions without imposing arbitrary, exclusive customer groups. A useful cluster analysis would require a method for binary responses and weights, stability checks, adequate group sizes, and a clear decision that benefits from segments. None was established as necessary here, and grouping financially vulnerable people for harmful credit targeting would be inappropriate. [Segmentation assessment](segmentation_assessment.md)

## Business interpretation

### 13. What was the most interesting finding?

The change in the income comparison across model specifications was especially interesting because it showed how much an interpretation can depend on the question a model asks. The high-minus-low comparison changed from −12.4 points in M2 to +7.8 in the full model. It is a reason to investigate financial context carefully, not proof that income or financial well-being caused purchase delay. [Income diagnostic](../reports/research_extension/income_diagnostic_report.md)

### 14. What should a retailer investigate next?

A retailer could investigate whether customers can find and evaluate lower-priced alternatives that meet their quality needs. In 2025, 62.2% of surveyed adults reported switching to cheaper products because of higher prices, but SHED does not measure that retailer's assortment, customer satisfaction, or margins. Customer interviews and a controlled test could examine product discovery and comprehension before a broader change. [Decision framework](../reports/business_decision_framework.md)

### 15. How can businesses use the research without overgeneralizing?

Use it to frame questions, not to assume national patterns describe a particular customer base. The findings are weighted national, self-reported estimates, not price elasticity or evidence that a promotion will improve profit. A business should combine them with its own customer, category, competitor, service-quality, and financial evidence before making decisions. [Research report](../reports/executive_research_report.md)

### 16. How would you design a follow-up consumer survey?

I would first define the product category, audience, and decision, then use a suitable sample and neutrally worded questions about price, quality, alternatives, and purchase barriers. A probability-based panel is preferable for national population claims; a customer list answers a narrower customer question. I would pretest wording and routing, set quality checks and tabulation bases, and report missing responses. The [questionnaire](proposed_consumer_questionnaire.md) is a proposal and has not been fielded.

### 17. How would you evaluate a recommendation?

I would agree on a comparison, decision threshold, primary measure, and guardrails before a test. For example, a lower-priced product-discovery test might measure whether customers identify an acceptable option, alongside conversion, satisfaction, margin, and product mix. These are proposed measures, not results; the appropriate design and sample would depend on the business decision. [Decision framework](../reports/business_decision_framework.md)

## Limitations and contribution

### 18. What are the main limitations?

The survey is self-reported and cross-sectional, and association does not establish cause. Weights do not remove all bias; sufficient design information was not identified for fully design-adjusted model uncertainty. The historical comparisons have wording and context limitations, the wider variable checklist is incomplete, and SHED cannot measure a particular retailer's customers, quality, or profit. The 69 missing BNPL most-important-reason responses have unknown reasons for missingness. [Methodology and risks](methodology_and_risks.md)

### 19. What would you improve with more data?

I would add appropriately consented customer research and, if available, product-level prices, quality information, purchases, returns, and costs for a defined business question. A suitable comparison or experiment could test a specific proposed intervention. More detailed survey-design information would also improve uncertainty assessment. These are future possibilities, not data or studies completed in this project.

### 20. What did you personally contribute, and how did you use AI?

I defined the research questions and scope, supplied the personal and business context, made decisions about priorities, and reviewed the findings and project direction. AI-assisted development supported coding, analysis, documentation, and review. The project is independent: I did not conduct a client engagement or claim that the proposed survey and experiments occurred. [Project README](../README.md)

### 21. What did you learn?

I learned to pay close attention to what each survey question measures and who belongs in its denominator. The CSV issue showed why preserving sources and validating an alternative format matter; the income diagnostic showed why I should examine model assumptions before explaining a reversal. Benchmark checks and clear limitations help make findings easier to evaluate.

### 22. How does this prepare you for a research role?

It gave me a way to practice connecting a business question to a documented data source, checking the evidence, and communicating what a result can and cannot support. The project combines my interest in consumer needs with weighted survey analysis and an actionable follow-up research plan. It is independent portfolio work, not a substitute for claiming client or industry experience I have not had.
