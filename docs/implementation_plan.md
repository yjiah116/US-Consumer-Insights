# Phased Implementation Plan

## Proposed project structure

```text
consumer-insights-shed/
├── data/
│   ├── raw/                 # Original Federal Reserve files; never modified
│   ├── interim/             # Git-ignored validation/processing outputs
│   └── processed/           # Git-ignored analysis-ready Parquet/CSV
├── docs/
│   ├── research_plan.md
│   ├── data_dictionary.md
│   ├── data_quality_report.md
│   └── methodology_and_limitations.md
├── notebooks/               # Numbered, read-only exploratory narratives
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── src/
│   ├── config.py
│   ├── validate_data.py
│   ├── build_analytic_data.py
│   ├── analysis.py
│   └── survey_stats.py
├── app/
│   └── streamlit_app.py
├── tests/
├── outputs/
│   ├── figures/             # Static exports used in documentation
│   └── tables/              # Reproducible result tables
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

The raw CSV and codebook currently reside at the workspace root. On approval, they will be copied or moved into `data/raw/` without alteration, with the original filename retained. `data/raw/`, `data/interim/`, `data/processed/`, and generated outputs will be Git-ignored unless a small, non-sensitive derived artifact is deliberately approved for versioning.

## Phases and approval gates

| Phase | Work | Primary deliverables | Gate |
| --- | --- | --- | --- |
| 0. Planning (complete) | Inspect workspace and official documentation; define questions, variables, methods, and limitations. | `docs/research_plan.md`, this plan | Approval required before analysis work. |
| 1. Foundation | Initialize repository locally; create structure, environment specification, `.gitignore`, provenance manifest, and test skeleton. | Reproducible project scaffold | Confirm whether to initialize Git if not already present. |
| 2. Data audit and dictionary | Validate raw file integrity; review selected-variable codebook entries; document labels, missingness, routing, weights, and quality risks. | Data dictionary and quality report | Review variable definitions and eligibility rules before modeling. |
| 3. Cleaning pipeline | Write tested pandas pipeline producing a documented analysis-ready dataset; retain raw data unchanged. | `src/` pipeline, tests, processing log | Verify pipeline outputs and row/accounting checks. |
| 4. SQL and exploratory analysis | Load analytic data into DuckDB or SQLite; write reproducible queries; produce weighted descriptive tables. | SQL scripts, exploratory notebook, outputs | Review preliminary descriptive findings. |
| 5. Statistical analysis | Estimate confidence intervals and adjusted association model; perform diagnostics and sensitivity analyses. | Methods note, model tables, visualizations | Review results before recommendations. |
| 6. Executive narrative | Translate validated evidence into recommendations, including evidence strength and limitations. | Executive summary and recommendation matrix | Approve narrative framing. |
| 7. Dashboard | Build a Streamlit/Plotly dashboard from validated result tables, with denominator and methodology disclosures. | Interactive app | Deferred by request. |
| 8. Portfolio packaging | Write README, usage instructions, screenshots, citations, and interview talking points; conduct final reproducibility run. | Professional repository documentation | Explicit approval required before any GitHub publication. |

## Environment requirements

Already available: Python 3.12.4, Git, pandas, pypdf, pyarrow and pytest. `requirements.txt` describes the current ingestion dependencies. SQL implementation can use SQLite without a new dependency; DuckDB is optional if needed later.

## Current status and gate

Local Git and source preservation are complete. The Stata file is the approved primary source; full Parquet and missing-tag checks and a clean-environment run have passed. All 35 selected variables have a codebook entry and an observed range checked against the codebook. The dictionary still requires item-by-item response-label and questionnaire eligibility verification; range validation does not establish category-label equivalence. `verification_checklist.md` records the limits. Complex-design details are not required to proceed with weighted descriptions, but full design-adjusted inference is not established. Do not begin consumer analysis until the remaining essential dictionary checks are resolved and the user approves the research design. Dashboard development and GitHub publication require separate authorization.

Module readiness: price-response and delay descriptions, age/income cross-tabs, and BNPL adoption/reasons/categories remain conditional on the unfinished item-by-item dictionary verification; do not confuse this with a requirement for complex-design fields. For BNPL5, report the eligible users, valid responses and missing counts separately; the reason for the 69 missing values remains unknown and is not an automatic blocker once definitions are documented. Optional regression and segmentation remain deferred.
