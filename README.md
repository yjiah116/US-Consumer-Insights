# U.S. Consumer Insights: Purchasing Behavior Under Price Pressure

**Yukari “Jiah” Teranishi** | Independent research | December 2026

[Explore the live consumer insights dashboard](https://yjiah-consumer-insights.streamlit.app/)

![Consumer insights dashboard overview](reports/dashboard/screenshots/overview-desktop.png)

I used the Federal Reserve's 2025 Survey of Household Economics and Decisionmaking (SHED) to study how U.S. adults adjusted to higher prices, delayed major purchases, and used Buy Now, Pay Later (BNPL). This independent project connects my background in marketing and business analytics with questions for consumer insights and retail marketing teams.

## Why I chose this research

I have been interested in product development since high school, especially why consumers choose one product over another. After studying marketing at George Mason University and graduating in 2024, I wanted stronger quantitative skills to support those explanations with evidence. That led me to the M.S. in Business Analytics program at The George Washington University.

I lived in Arkansas before moving to Northern Virginia in 2022. Differences in living costs and changes in everyday prices made me curious about how people adjust what they buy. I chose real survey data from the Federal Reserve to explore that question. As a research analyst, I want to understand the trade-offs consumers make among price, quality, convenience, and brand, and help businesses investigate those needs before making decisions.

SHED provides a national survey, published weights, and documented questions on price responses and payment choices. Earlier SHED releases provide historical context; BLS CPI describes price changes over time, while BEA regional price parities compare price levels across places. Neither source identifies individual SHED respondents' local experiences.

The [research reflection](reports/research_reflection.md) explains my motivation and the limits of what this survey can answer. A [follow-up questionnaire](docs/proposed_consumer_questionnaire.md) is proposed research; it has not been fielded.

## Key findings

Among U.S. adults, weighted estimates show that:

| Reported behavior | Estimate |
| --- | ---: |
| Switched to cheaper products because of higher prices | 62.2% |
| Used less or stopped using products because of higher prices | 59.7% |
| Delayed a major purchase because of higher prices | 45.6% |
| Used BNPL in the previous year | 16.5% |

The price-response questions allow multiple answers. These are self-reported survey estimates, not price elasticity or retailer-specific results.

The historical extension compares the same four selected SHED items using each year's cross-sectional weight. From 2022 to 2025, the share reporting reduced or discontinued product use was 66.3% and 59.7%, respectively; past-year BNPL use was 12.1% and 16.5%. These are repeated cross-sectional estimates, not within-person changes or significance tests. [Historical and price context](reports/research_extension/historical_context_report.md).

## What the models add

The observed purchase-delay rate was 55.2% among adults ages 35–44 and 24.9% among adults ages 75+. In the full model, standardized estimates were 50.6% and 33.7%. Subtracting the displayed rounded values gives gaps of 30.3 and 16.9 percentage points; calculating from unrounded values gives **30.4 and 17.0 points**, respectively. The comparison narrows after standardization but remains descriptive and model-dependent.

The income comparison changed direction after adding current financial circumstances. A focused diagnostic shows the high-minus-low income contrast was −12.4 points in M2, −6.7 after adding emergency funds alone, and +7.4 after adding self-assessed financial well-being alone. These are model comparisons, not evidence that one measure caused the reversal. See the [income diagnostic](reports/research_extension/income_diagnostic_report.md) and [model report](reports/advanced_analysis/advanced_report.md).

## Research quality

- The official Stata file contains **12,934 respondents** and was checked against the survey documentation. The original source files remain local.
- The analysis uses the Federal Reserve cross-sectional weight. Five published benchmarks match after rounding to the reported whole percentage.
- Sensitivity checks examine survey imputations, weighting, and influential observations. Selected estimates and model results were independently recalculated.
- The most recent complete project suite passed **35 tests** in the documented Windows environment. The separate aggregate-only dashboard test and clean-install results are described in the [reproducibility review](docs/reproducibility_review.md).
- The official CSV has a documented parsing issue; the Stata file is the analytical source. The wider 35-variable checklist is not fully verified.

## Dashboard

The Streamlit app uses aggregate outputs only. It supports age or income comparisons, model-specification selection, BNPL questions, and chart-data tables with denominators. It does not calculate unsupported age-by-income intersections.

![Advanced analytics dashboard](reports/dashboard/screenshots/advanced-desktop.png)

Run locally with Python 3.12.4:

```text
python -m venv .venv
```

Activate the environment, then run:

```text
python -m pip install -r requirements-lock.txt
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

The dashboard does not need respondent-level data. Non-Windows execution and a complete assistive-technology review have not been verified.

## Business applications

The findings can guide research on lower-priced product discovery, unit-price presentation, major-purchase journeys, and payment terms. The [decision framework](reports/business_decision_framework.md) proposes customer research and experiments with measures and guardrails. It does not claim that any intervention has improved commercial outcomes.

## My role and lessons

I defined the research questions and scope, selected the business context, reviewed the findings and directed the project. AI-assisted development supported the coding, analysis, documentation and reviews. This work reinforced the importance of checking survey routing and denominators, comparing estimates with published benchmarks, and separating observed associations from business hypotheses. The proposed customer survey and experiments have not been conducted.

## Research FAQ

- **Why SHED?** It provides documented national questions and weights relevant to purchasing behavior and payment choices.
- **Why use the Stata file?** The official CSV had parsing problems; the Stata source was validated for the selected analyses.
- **What should a retailer do with the findings?** Use them to develop customer research questions, not as proof that a particular price or promotion will work.
- **What did I contribute?** I directed the research scope and business context and reviewed the results, with AI assistance in development and review.

See the [complete research FAQ](docs/research_faq.md) for the model decisions, limitations, and proposed follow-up research.

## Project deliverables

- [Executive research report](reports/executive_research_report.md) and [PDF report](reports/executive_research_report.pdf)
- [Client presentation](reports/consumer_insights_presentation.pptx) and [presentation outline](reports/client_presentation_outline.md)
- [Technical methodology appendix](reports/technical_methodology_appendix.md) and [model specification](docs/advanced_model_specification.md)
- [Business decision framework](reports/business_decision_framework.md) and [demonstration script](reports/demonstration_script.md)
- [Dashboard instructions](dashboard/README.md), [validation results](docs/stata_validation.md), and [reproducibility review](docs/reproducibility_review.md)
- [Historical and price context](reports/research_extension/historical_context_report.md), [income diagnostic](reports/research_extension/income_diagnostic_report.md), and [proposed questionnaire](docs/proposed_consumer_questionnaire.md)

## Architecture and tools

```mermaid
flowchart LR
    A[Official Stata and codebook<br/>local only] --> B[Python ingestion and checks]
    B --> C[pandas analysis and statsmodels]
    C --> D[Approved aggregate tables]
    D --> E[Plotly and Streamlit dashboard]
    C --> F[Reports and presentation]
```

Python and pandas handle processing and analysis; statsmodels fits the association models. SQL provides a purchase-delay query example. Plotly and Streamlit support exploration, and Git is used for version control.

## Reproduce the research

Download the [official 2025 Stata dataset and codebook](https://www.federalreserve.gov/consumerscommunities/shed_data.htm). Extract `public2025.dta` and place it and `SHED_2025codebook.pdf` in `data/raw/`. Source files, respondent-level processed data, and missing-value sidecars are excluded from the proposed repository.

```text
python src/ingest_stata.py
python src/consumer_insights.py
python src/write_consumer_report.py
python src/model_purchase_delay.py
python src/write_advanced_report.py
python src/fetch_extension_sources.py
python src/analyze_historical_context.py
python src/investigate_income_models.py
python -m unittest discover -s tests -p "test_*.py"
```

The extension scripts download official 2022–2024 SHED files, BLS CPI API responses, and BEA regional price tables into ignored local storage. Existing downloaded files are preserved and checked against the local source manifest. BLS's bulk download returned an access error in this environment; the scripts use its official API. The optional Consumer Expenditure Survey was not added.

To rebuild the PDF and PowerPoint from the approved aggregate tables, install `requirements-showcase.txt` in the same environment and run `python src/build_showcase.py`. The application and core analysis do not require the optional PowerPoint package.

The survey is cross-sectional and self-reported. Weighting does not remove all bias, and public design information was insufficient for fully design-adjusted model uncertainty. The hypothetical retailer is a research scenario; this project was not commissioned or endorsed by the Federal Reserve or Ipsos. Automated development assistance was used in preparing and reviewing project materials; the documentation and validation records describe the resulting work and its limits.

**Sources:** Board of Governors of the Federal Reserve System, *Survey of Household Economics and Decisionmaking* [dataset] (Washington: Board of Governors, 2026), [DOI](https://doi.org/10.17016/datasets.002); [U.S. Bureau of Labor Statistics CPI](https://www.bls.gov/cpi/); and [U.S. Bureau of Economic Analysis regional price parities](https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area).
