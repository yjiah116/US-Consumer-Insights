# Descriptive analysis traceability

## Approved research extension

The 2022–2025 `INF3_a`, `INF3_b`, `INF3_e` and `BNPL1` items, their item-imputation flags, and annual cross-sectional weights are processed by `src/analyze_historical_context.py`. Annual estimates, valid counts, flag sensitivity and published benchmarks are in `reports/research_extension/shed_trends.csv`; source, period, wording and limits are in `docs/extension_methodology.md` and `reports/research_extension/historical_context_report.md`. The same script produces the separately defined CPI and BEA RPP context tables from official sources recorded in `source_manifest.csv`. No geographic SHED estimate is produced.

`src/investigate_income_models.py` refits the documented 2025 model specifications and produces the four income-diagnostic aggregate tables and `reports/research_extension/income_diagnostic_report.md`. The block comparisons are standardized associations, not causal decompositions; small cells are suppressed. The proposed questionnaire is a study design and has not been fielded.

The 2025 Federal Reserve SHED Stata source is identified by SHA-256 in `src/consumer_insights.py`. Each output row in `reports/consumer_insights/metrics.csv` records the original variable, research module, population segment, unweighted eligible and valid bases, missing count, yes count, weighted numerator and denominator, weighted percentage, weight-only effective n, suppression status and comparison with its national metric. Codebook definitions and pages are in `data_dictionary.md`; source routing is in `methodology_and_risks.md`.

| Finding family | Source variables | Eligible population | Source and calculation |
| --- | --- | --- | --- |
| Price responses and purchase postponement | `INF3_a`–`INF3_f`, `INF3_e_iflag` | All 2025 adults, valid item response | `src/consumer_insights.py`, `estimate`; codebook PDF pp. 80–81; questionnaire INF3 |
| Spending and financial context | `I21_b`, `I20`, `INF4`, `B2` | All adults, valid item response; B2 only defines a cross-tab | Same script and function; codebook PDF pp. 5, 79–80 |
| Demographic comparisons | `ppagecat`, `ppinc7` | Valid adults in the named profile category | Same script and function; codebook PDF pp. 98 and 100 |
| BNPL adoption | `BNPL1` | All adults with valid response | Same script and function; codebook PDF p. 55 |
| BNPL motivations and categories | `BNPL4_a`–`BNPL4_g`, `BNPL6_a`–`BNPL6_g` | Past-year BNPL users with valid item response | Same script and function; codebook PDF pp. 56–59 |
| Most important BNPL reason | `BNPL5` | Past-year users with a valid BNPL5 value; 69 missing separately recorded | Same script and function; codebook PDF pp. 57–58 and questionnaire BNPL5 routing |

All descriptive estimates use `weight` and are not causal estimates. `delay_sensitivity.csv` records the comparison excluding the 52 official imputation-flagged values. `benchmarks.csv` identifies the five Federal Reserve published whole-percent validation targets. The SQL query in `sql/purchase_delay.sql` is independently compared with the pandas results by `tests/test_consumer_insights.py`. The report generator `src/write_consumer_report.py` reads the saved aggregate outputs and does not access individual records.

Advanced association analysis uses the same `INF3_e` outcome and `weight`, plus codebook-verified `ppagecat`, `ppeducat`, `ppinc7`, `ppemploy`, `L0_b`, `EF1` and `B2`. `docs/advanced_model_specification.md` identifies questionnaire definitions, model formulas, reference groups and weight treatment. `src/model_purchase_delay.py` validates and fits the models, then saves coefficients, standardized probabilities, diagnostics and sensitivity comparisons under `reports/advanced_analysis/`. `src/write_advanced_report.py` constructs the report from those outputs. `tests/test_advanced_analysis.py` checks model accounting, coefficient transformations, standardized estimates and chart generation. These are association models; no full design-based standard errors or causal interpretation is claimed.
