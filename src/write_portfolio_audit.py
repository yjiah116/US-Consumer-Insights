"""Assemble the audit report from independent reconciliation outputs."""
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/portfolio_audit'
m=pd.read_csv(OUT/'metric_reconciliation.csv')
models=pd.read_csv(OUT/'model_reconciliation.csv')

def f(x,d=2): return '—' if pd.isna(x) else f'{float(x):.{d}f}'
metric_rows=[]
for r in m.itertuples():
    benchmark='—' if pd.isna(r.published_whole_percent) else f'{r.published_whole_percent:.0f}%'
    metric_rows.append(f'| {r.metric} | {r.population} | {r.unweighted_yes_n:,}/{r.valid_n:,}; {r.missing_n:,} missing | {f(r.independent_percent,4)}% | {f(r.existing_percent,4)}% | {f(r.dashboard_source_percent,1)}% | {benchmark} | {r.difference_pp:+.2g} | {r.status} |')
model_rows=[f'| {r.model} | {r.category} | {r.independent_percent:.4f}% | {r.existing_percent:.4f}% | {r.difference_pp:+.2g} | {r.status} |' for r in models.itertuples()]
metrics='\n'.join(metric_rows); model_table='\n'.join(model_rows)
report=f'''# Independent-style portfolio audit

**Assessment date:** 2026-12-28. **Scope:** current local files, independent recalculation from the official 2025 Stata file, existing Streamlit application and reports. This is an independent-style review performed within the same project environment, not an external professional certification. No deployment or publication was performed.

## Executive assessment

**Score: 71/100.** The project has a strong, independently reproducible quantitative core and credible caveats, but a full clean-environment rerun of the current dashboard, final post-remediation browser testing, cross-platform verification, and complete accessibility review are not established. A source-version anomaly must be resolved or transparently documented before public release. The local dashboard is at `http://127.0.0.1:8501` while its Streamlit process is running. Recommended release status is **No-go for GitHub publication today**, not because the survey is inherently unusable, but because correctable release checks remain open.

| Rubric category | Score | Evidence and reason for deduction |
| --- | ---: | --- |
| Research design and methodology | 12/15 | Defined hypothetical retail decisions, explicit U.S.-adult population, verified question wording and noncausal scope. The complete 35-variable label/routing checklist remains partially unresolved, and the survey is not a retailer-specific sample. |
| Data quality and validation | 11/15 | Source checksum, respondent uniqueness, missing tags, five benchmark checks and independent reconciliation are documented. Official site/file disagreement on `BK58` remains unresolved; the source is not to be redistributed. |
| Statistical analysis and interpretation | 15/20 | Independently refitted M2/M3 selected standardized estimates match; weights and specification sensitivity are explained. Full survey-design variance and uncertainty are not available, and some joint cells are sparse. |
| Business relevance and recommendations | 14/20 | Findings are connected to research questions, experiments and KPIs without guaranteed outcomes. Proposed experiments lack client-specific context, decision thresholds and commercial evidence. |
| UI/UX and storytelling | 10/15 | Seven topical pages, data tables, clear subgroup bases and explicit limitations support exploration. Mobile and screen-reader coverage are incomplete; an Impeccable contrast warning remains unresolved. |
| Software engineering and reproducibility | 6/10 | Modular aggregate data access, independent checks and a SQL comparison exist. Latest end-to-end test/screenshot refresh and fresh complete environment are blocked; dependency ranges are not locked and one capture utility is Windows-specific. |
| GitHub portfolio presentation | 3/5 | The README now leads with business context, results, preview, run steps and attribution. No commits, public release, clean-clone verification or approved release package exists yet. |
| **Total** | **71/100** | Weighted sum of the categories above; not a hiring-outcome prediction. |

### Professional lenses

- **Market Research Director:** The brief defines a real decision context and appropriate caveats; the client is explicitly hypothetical. A source-version discrepancy and incomplete item-level verification require transparent follow-up.
- **Consumer Insights Manager:** The story makes price response, purchase timing and payment needs actionable as hypotheses; company-specific research is still needed before implementation.
- **Statistical Methodologist:** Weights, references and standardization are stated; income comparisons reverse across specifications, so causal or significance claims would be inappropriate. Joint age-income cells are sparse.
- **Consulting Manager:** The evidence-to-question-to-test chain is present; prioritization would improve with actual category economics, implementation constraints and pre-agreed success thresholds.
- **Senior Data Analyst:** Reconciliation was recomputed from the official file and an independent SciPy implementation; selected results agree. Tests do not substitute for a full codebook audit of every variable.
- **Product Designer:** The research navigation and noncausal disclosures are visible; charts now have semantic table alternatives, while mobile and assistive-technology coverage are not complete.
- **Software Engineering Reviewer:** Presentation reads aggregate files, and SQL matches pandas for the verified query. Error-handling and unit checks exist, but reproducible packaging, cross-platform capture and complete clean-environment tests need work.
- **Technical Hiring Manager:** Survey weighting, official benchmarks, transparent limitations and sensitivity analysis distinguish this from a routine dashboard. There is insufficient evidence to guarantee recruiting outcomes.

## Independent quantitative reconciliation

`src/independent_audit.py` reads the checksum-verified official Stata file directly and recomputes each valid-domain weighted numerator, denominator, unweighted n and missing count without using the original aggregate calculation functions. Rows below are percent. The dashboard column is the value implied by its aggregate input and one-decimal display formatting; not every individual metric was separately read from a rendered page. The existing report and dashboard share aggregates, so agreement between them alone is not independent evidence. Exact weight sums and unweighted results are in [metric_reconciliation.csv](../reports/portfolio_audit/metric_reconciliation.csv). Official benchmarks are whole-percent values; a nonzero difference from an unrounded calculation is expected and is not exact equality.

| Metric | Eligible population | Yes / valid n; missing | Independent | Existing aggregate | Dashboard expected | Official | Delta vs aggregate (pp) | Status |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
{metrics}

Source definitions: [2025 codebook](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf), especially PDF pp. 1, 55–59, 79–81, 98 and 100; [questionnaire and eligibility](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm). The BNPL5 item has 2,004 eligible users, 1,935 valid values and 69 missing; missing reasons remain unknown. Published comparators are [Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) and [Appendix B](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-b.htm). The five benchmark estimates agree to published whole-percent rounding; exact differences are retained in `reports/consumer_insights/benchmarks.csv`.

## Independent model and methodology review

An independent SciPy BFGS implementation rebuilt dummy variables and maximized the weighted Bernoulli likelihood directly, then standardized predictions over the weighted sample. Selected adjusted probabilities were compared to the existing statsmodels output without reusing its fitting or prediction functions. The maximum absolute gradient was below 1e-4 in each independently fitted model. The results below agree to better than 0.0001 percentage points; see [model_reconciliation.csv](../reports/portfolio_audit/model_reconciliation.csv).

| Model | Group | Independent | Existing | Delta (pp) | Status |
| --- | --- | ---: | ---: | ---: | --- |
{model_table}

The original model has a clear binary outcome, prespecified categories and references, 12,934 complete released records, no missing-row exclusions and 52 imputed outcomes. `freq_weights` implements a weighted score, not literal independent replications; conventional model errors are not treated as design-adjusted. All models converged. The largest dummy-variable VIF was 7.92, the minimum age-by-income cell n was 12 and 374 approximate Cook distances exceeded 4/n. The top-1% influence sensitivity changed a displayed standardized probability by up to 3.21 points; the model report discloses this and warns that the standardization population changes. Age–income interaction and clustering were reasonably deferred. The 4/n influence rule, VIF and weighted GLM diagnostics are working-model diagnostics rather than complete survey-design diagnostics.

The $150,000+ versus under-$10,000 standardized comparison changes from 35.6% versus 48.0% in M2 to 44.4% versus 36.6% in M3. Financial well-being and emergency funds are contemporaneous, potentially affected by the same economic circumstances, and not an independently established causal adjustment set. The dashboard distinguishes observed weighted rates from standardized model estimates, warns against causal interpretation, and does not report significance, design-adjusted intervals or odds ratios as probabilities. Some counterfactual covariate combinations have limited support. **Interpret the comparison as specification-sensitive, not a stable income ranking.**

## Business decisions and traceability

| Evidence and original measure | Business question / stakeholder | Test and KPI | What is still needed |
| --- | --- | --- | --- |
| `INF3_a`: 62.2% switched to cheaper products. | Retail marketing: can customers identify credible lower-priced options? | Test unit-price clarity and discovery; measure comprehension, selection and margin. | Category mix, price perceptions, competitor assortment and representative customer research. |
| `INF3_e`: 45.6% delayed a major purchase. | Retail strategy: where do high-ticket journeys stall? | Study actual journeys and test total-cost presentation; measure completion and comprehension. | Product-specific timing, purchase intent, transactional behavior and experiment design. |
| `I20`, `I21_b`, `B2`: reported spending and finances vary. | CX: is total cost clear across customers? | Test transparent pricing and choices; measure satisfaction and complaints. | Household-level context and company customer evidence; self-report is not an individual affordability assessment. |
| `BNPL1`, `BNPL4_b`, `BNPL4_e`: 16.5% of all adults used BNPL; user reasons include payment spreading and affordability. | Product/CX: do users understand terms? | Test disclosures and evaluate fees, late payments and comprehension. | Consumer-protection review, lender terms, fee data and customer outcomes; never target financial vulnerability with harmful credit. |
| M2/M3 income comparison reverses. | Insights: which needs matter beyond demographic bands? | Conduct qualitative interviews and controlled message tests; measure comprehension and conversion alongside fairness. | Model uncertainty and customer-specific evidence; this is not an income-based causal recommendation. |

The [traceability map](analysis_traceability.md), [research plan](research_plan.md) and [model specification](advanced_model_specification.md) connect questions, variables and analysis scripts. The current business report is substantive but long for an executive: a one-page decision brief followed by a technical appendix and a short presentation would improve executive use without removing research evidence.

## Task-based UX and visual audit

The local app was started on loopback only. Seven desktop and seven mobile-emulated screenshots were captured during implementation; screenshots and AppTest page runs predate the final complementary-suppression modification. The following assesses the observed pre-remediation app and source; it is not a substitute for a new end-to-end user session after that modification.

| Task | Evidence and status |
| --- | --- |
| Find national postponement | **Observed:** overview and purchase pages show 45.6%; correct base in source. |
| Compare age groups | **Observed:** purchase page has an age selector and national reference; earlier filter test selected 35–44 with n=2,207. |
| Find common price responses | **Observed:** overview and spending pages show ranked weighted bars and multiple-response note. |
| Separate BNPL adoption and motives | **Observed:** payment page labels all-adult and BNPL-user bases; BNPL5 tab discloses 2,004/1,935/69 in source. Final suppression UI has not been rerun in a browser. |
| Compare observed and adjusted estimates | **Observed:** advanced page shows distinct series and supports model selection in earlier test. |
| Understand income caution | **Observed in source:** advanced page explains direction changes and noncausal limitation; a fresh task-based user session has not been performed. |
| Locate methodology and source | **Observed:** methodology page has source links, denominators and benchmark table. |
| Find a business decision | **Observed:** business page provides evidence, questions, test, KPI and limitation. |

Impeccable's source scan returned no findings, but Python/Streamlit rendering limits the meaning of that scan. A rendered overview scan reported small source text and a contrast warning; source text size was fixed, while the last detector still reported a low-contrast label. A subsequent DOM inspection found visible navigation and metric labels in different computed colors, so the warning's exact target remains unconfirmed rather than dismissed. Independent design review identified hover-only chart details and compressed mobile labels; semantic HTML tables and wrapped chart labels were implemented. Their final browser/assistive-technology validation is still open. Captured screenshots are not evidence of physical-device or screen-reader compliance. See the [Impeccable design audit](dashboard_design_audit.md), [dashboard design](../DESIGN.md), [dashboard instructions](../dashboard/README.md), and `reports/dashboard/screenshots/`.

## Functional and engineering findings

Before the final suppression change, automated Streamlit checks passed all seven pages, selected age and model controls, missing-output handling and chart construction; 10 dashboard tests passed. After the change, 6 aggregate data tests, 5 descriptive tests, 3 model-output tests and 2 CSV-format checks passed in the existing environment. The CSV checks confirm the expected strict parsing failure and are skipped if the optional CSV is not supplied; they do not assert that the CSV is clean. The latest full Streamlit AppTest rerun was not completed: automatic approval review failed because the session hit its usage limit. The issue is an environment review failure, not an observed test failure. The currently rendered application and screenshot set have not been fully recaptured after the last change.

Architecture separates aggregate data loading, views and Plotly components. Application code does not load respondent records. The SQL example was checked against pandas; it is an illustration, not a production database. The `.venv` used in an earlier Stata-ingestion check has pandas, pypdf and pyarrow but does not contain the later dashboard/model packages. Full current requirements, dashboard-only clean environment, and non-Windows execution were not independently verified. `tests/capture_dashboard.py` assumes a Windows Chrome path; this does not affect normal app execution but limits screenshot-tool portability. Requirement ranges are unpinned; private pandas Stata-reader attributes create upgrade risk. There is no project lockfile or packaged deployment configuration.

## Security, privacy and publication safety

`git log` reports no commits and `git ls-files` is empty, so there is no existing Git history to inspect beyond the uncommitted workspace. `git check-ignore` confirms `data/raw/`, `data/processed/`, missing-tag sidecars, `.venv/`, browser-profile data, installed `.agents/` skills and `.codex/` hooks are excluded from ordinary Git staging. No credentials were found in a limited filename-only scan of project text excluding raw data, dependencies, generated HTML and JSON; this is not a comprehensive secret scan. Do not force-add ignored files. Inspect any future staged diff and Git history before publication.

The official data page states that `BK58` was removed from the 2025 public files, but the checksum-verified downloaded Stata and CSV headers both still contain a `BK58` field, and the Stata field contains free-text values. This field is not used in the research or dashboard. The original and processed respondent-level files remain ignored and should not be published. Seek clarification from the Federal Reserve or obtain and verify a corrected version before any redistribution of source or processed records. Do not paste or publish the field contents. The [Federal Reserve disclaimer](https://www.federalreserve.gov/disclaimer.htm) says Board website material is generally public domain unless otherwise indicated, with separate permissions for identified non-Board material; this does not override prudence regarding respondent-level fields. The [2025 codebook](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf) requests the dataset citation used in the README.

The initial BNPL5 aggregate exposed an ostensibly suppressed small cell through numeric components and subtraction. Remediation now masks its numerator-related fields and a complementary category in the published aggregate; tests confirm two suppressed rows. This is an output reporting convention, not a confidentiality guarantee against access to the public-use survey data. Other displayed metrics were independently reconciled after regeneration.

## Prioritized issue register

| ID | Severity | Evidence / affected component | Impact | Resolution and acceptance criteria | Status |
| --- | --- | --- | --- | --- | --- |
| A1 | P1 | Official removal notice conflicts with `BK58` field in downloaded Stata/CSV; source files are ignored. | Source-version and possible free-text redistribution risk. | Keep originals and processed records out of Git; obtain Federal Reserve clarification or verify a corrected source before any redistribution. No raw contents in public outputs. | Open; exclusion controls verified. |
| A2 | P1 | Last full Streamlit tests and screenshots predate suppression remediation; approval review hit usage limit. | Final controls and visual states not revalidated after the last change. | Rerun all seven pages, BNPL5 suppression and desktop/mobile captures; require all tests and task checks to pass. | Open, blocked by approval-review availability. |
| A3 | P1 | Impeccable rendered scan still reports a low-contrast label; target not reproduced in inspected label list. | Possible readability/accessibility issue. | Identify rendered target in a current session, correct or document evidence-based false positive, and rerun detector. | Open. |
| A4 | P1 | Full current requirements and both clean-environment workflows not verified; existing venv lacks later packages. | A new reviewer may be unable to reproduce the app or model. | Install current requirements in a fresh isolated environment, run source and aggregate-only workflows and record versions/results; test at least one non-Windows OS before claiming portability. | Open; prior ingestion-only test passed. |
| A5 | P1 | BNPL5 suppression could be reversed from previously retained components. | Project disclosure rule was ineffective in exported aggregate. | Mask numerator-related fields and a complementary category; check no small cell is derivable by simple subtraction. | Resolved in generated outputs; 5 descriptive and 6 aggregate-data tests passed. |
| A6 | P2 | 35-variable verification checklist reports ranges but not complete category and routing review. | Overstating full survey-variable validation would reduce trust. | Finish item-by-item definitions, value labels and routing review for every publicly claimed variable; qualify current claims. | Open; selected audit metrics independently checked. |
| A7 | P2 | Screen-reader and physical-device testing absent; mobile chart was compressed. | Some readers may struggle to access comparisons. | Check all pages on mobile and with keyboard/screen reader; validate semantic alternatives and adjust chart layout as needed. | Partially addressed; semantic tables and wrapped labels added, final test open. |
| A8 | P2 | README previously omitted a concise preview and reproducibility path; dev tool files were untracked candidates. | Hiring reviewers could miss value or accidentally stage tools. | Add concise README and exclude local skill/hook/runtime folders; review staged package before publishing. | Addressed locally; clean-clone and staging review open. |
| A9 | P2 | A legacy CSV test treated the documented source-format failure as an unconditional suite error and required an optional file. | Clean research setups using only the approved Stata source could fail for the wrong reason. | Test the known strict parser error explicitly and skip the two CSV-specific checks if the optional CSV is absent; retain source checksum verification when present. | Addressed; 2 CSV-format tests passed locally. |

No unresolved P0 was established from the selected checks. An unresolved item is not proof that the corresponding result is wrong; a passing test is not proof of all other properties.

## Release readiness

| Area | Decision | Basis |
| --- | --- | --- |
| Research accuracy | Conditional Go | Selected metrics and five benchmarks independently reconcile; source discrepancy and broader codebook checklist remain. |
| Dashboard functionality | Conditional Go | Earlier page tests passed; final post-remediation E2E test is outstanding. |
| Statistical interpretation | Conditional Go | Selected refits match and limitations are stated; no full survey-design inference or causal claim. |
| Business communication | Conditional Go | Evidence-to-test chain exists; company-specific evidence and decision thresholds are needed. |
| Visual design | Conditional Go | Professional layout and pages observed; final Impeccable contrast warning requires investigation. |
| Accessibility | No-go | Complete keyboard, screen-reader, mobile and contrast verification is not established. |
| Reproducibility | No-go | Current full clean environment and cross-platform workflows are not verified. |
| Data privacy | Conditional Go | Local source and respondent-level outputs ignored; review staged files and resolve source-field anomaly before redistribution. |
| GitHub publication | No-go | Resolve A1–A4, rerun release checks, inspect the exact staged files and obtain explicit release approval. |

## Portfolio relevance and next steps

The work demonstrates survey-aware market research, consumer-insights framing, Python, a tested SQL query, data validation, descriptive BI, model interpretation, project documentation and ethical restraint. It is relevant to research, consumer-insights, business, marketing and data analyst roles, and provides useful evidence of consulting and strategy thinking. It does not by itself establish production-scale engineering, causality, company-specific ROI, or hiring outcomes.

Before release: resolve the source-field discrepancy; restore the ability to run the final app/browser checks; investigate contrast and complete accessibility testing; verify both clean-environment workflows; finish the selected-variable checklist; then inspect the staged repository and ask for explicit publication approval. No repository, history or source file was deleted or published during this audit.
'''
(ROOT/'docs/portfolio_audit.md').write_text(report,encoding='utf-8')
print('Wrote docs/portfolio_audit.md')
