# Consumer Insights Dashboard

## Start locally

From the repository root, create and activate a Python environment, install the project dependencies and start Streamlit:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Open the local address shown by Streamlit. The dashboard loads aggregate research outputs from `reports/consumer_insights/`, `reports/advanced_analysis/`, and `reports/research_extension/`. It does not read respondent-level files. If outputs are missing, follow the research and extension reproduction instructions in the root README, then restart the app. The app checks output columns, approved variables, denominators and benchmark status.

## Pages

- **Executive overview:** six national weighted measures, price-response chart and research context.
- **Spending & inflation:** reported price actions, demographic comparisons, separately weighted 2022–2025 survey estimates, CPI changes and regional price levels.
- **Purchase behavior:** national postponement and verified age or income groups, including valid n, yes n, weighted denominator for a selected group, national differences and effective n.
- **Payment insights:** BNPL adoption, demographic comparisons, motivations, categories and most-important-reason eligibility.
- **Advanced analytics:** observed versus model-standardized estimates, model controls, income-model block diagnostics, sensitivity and noncausal interpretation.
- **Business implications:** evidence, business questions, potential tests, KPIs and limitations.
- **Methodology & trust:** data source, weights, CSV/Stata provenance, benchmark checks, missingness and model limitations.

## Verification and limitations

Run `python -m unittest discover -s tests -p 'test_dashboard*.py' -v` from the repository root. Research data are precomputed single-dimension aggregates: the app deliberately does not offer an age-by-income cross-filter or recompute subgroup estimates. The BNPL5 single-choice distribution uses primary and complementary suppression to avoid recovering one small cell by subtraction; this is a reporting convention, not a confidentiality guarantee for the separately accessible Federal Reserve public-use data. Model plots show associations without fully design-adjusted intervals or significance tests. The benchmark validation table compares rounded published values; it does not validate every possible analysis. Current application tests and desktop and emulated-mobile screenshots include the suppression changes. Physical-device, screen-reader and full keyboard audits remain unverified.

Representative images are in `reports/dashboard/screenshots/`. This is independent portfolio research; no Federal Reserve or Ipsos sponsorship or endorsement is implied.
