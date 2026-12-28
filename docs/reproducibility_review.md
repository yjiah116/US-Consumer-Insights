# Reproducibility review

## Final publication check

The complete suite again reported 35 passing tests and the aggregate-only dashboard suite reported 16 passing tests. Both processes exited successfully, but Python emitted a Windows `PermissionError` during cleanup of a temporary directory after reporting `OK`; the directory is in ignored local scratch space and is not part of the publication manifest. This cleanup warning was not resolved in this environment. `pip check`, the 123-file publication check, and the showcase consistency check passed. The final PDF was rendered for review. PowerPoint was rendered in the preceding extension review; an attempted repeat native export in the final sandbox did not complete, so the rebuilt file's visual check relies on that preceding render and the automated slide-content and bounds checks. The intervening build change only updates presentation metadata.

## Research extension verification, 2026-12-28

The locked Python environment regenerated the four historical and price-context tables and four income-diagnostic tables in a separate ignored project copy. All eight tables matched the retained outputs with relative and absolute tolerance `1e-7`. Historical source archives and the 2025 Stata file are checked against recorded SHA-256 values; source URLs, dates, sizes and checksums are in `reports/research_extension/source_manifest.csv`. The official BLS bulk endpoint returned HTTP 403, so the official BLS API was used instead. October 2025 CPI remains unavailable in the API response and was not interpolated.

All 16 annual Federal Reserve comparisons match published whole-percent rounding. The item-imputation sensitivity changes the annual estimates by at most 0.07 percentage points; excluding flagged records also changes the population being estimated. The full suite passed 35 tests, with no failures or skips. A separate aggregate-only dashboard copy without a `data/` directory passed 16 tests. An earlier full-suite run started before four new screenshots had been created and failed the manifest check; it passed after capture completed. The checks are local to Windows and do not establish cross-platform reproducibility.

## Locked-install verification, 2026-12-28

A second, new project-local virtual environment was created using Python 3.12.4 and installed directly from the recorded lock file. `pip install -r requirements-lock.txt` and `pip check` both completed successfully. The following local-only commands were run after copying the official Stata file, codebook and scripts into an ignored isolated research workspace:

```powershell
python -m venv .lock-verification
.\.lock-verification\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.lock-verification\Scripts\python.exe .lock-run/src/ingest_stata.py
.\.lock-verification\Scripts\python.exe .lock-run/src/consumer_insights.py
.\.lock-verification\Scripts\python.exe .lock-run/src/model_purchase_delay.py
.\.lock-verification\Scripts\python.exe -m unittest discover -s .lock-dashboard/tests -p 'test_dashboard*.py'
```

The locked environment ingested 12,934 rows and 817 columns, preserved 2,563,904 missing-tag entries and passed the Parquet round trip. Descriptive generation passed five published benchmark checks; all three models converged. Both research-report generators ran successfully. Five output tables—metrics, benchmarks, adjusted probabilities, sensitivity and coefficients—matched the existing outputs using `assert_frame_equal` with relative and absolute tolerance 1e-7. A separate aggregate-only copy had no `data/` directory, returned HTTP 200 from the Streamlit health endpoint, and passed 15 dashboard tests. The complete current project suite then passed 30 tests with no skips, using the local official source files; the publication test was repeated after the final scanner adjustment and passed. The isolated source workflow also ran 14 tests, with 12 passes and two optional CSV checks skipped because that copy had no CSV. The source paths in scripts are project-relative; an actual non-Windows run remains unverified because no such host was available. The historical review below describes the prior environment, before this separate lock-file installation.

Reviewed 2026-12-28 on Windows with Python 3.12.4. A new isolated `.audit-venv` was created, and `python -m pip install -r requirements.txt` succeeded. The resulting dependency set is recorded in `requirements-lock.txt`; `python -m pip check` reported no broken requirements. Key versions: pandas 2.3.3, Plotly 6.9.0, Streamlit 1.69.0, statsmodels 0.14.6, SciPy 1.18.1, matplotlib 3.11.2, pyarrow 23.0.1, pypdf 6.21.4 and NumPy 2.6.0. The environment was installed from version ranges, then frozen; a second independent installation from the lock file was not performed.

The source-dependent workflow ran in an isolated ignored copy containing the official Stata file and codebook:

```powershell
python -m venv .audit-venv
.\.audit-venv\Scripts\python.exe -m pip install -r requirements.txt
.\.audit-venv\Scripts\python.exe .audit-run/src/ingest_stata.py
.\.audit-venv\Scripts\python.exe .audit-run/src/consumer_insights.py
.\.audit-venv\Scripts\python.exe .audit-run/src/model_purchase_delay.py
```

Ingestion completed for 12,934 rows and 817 columns, with 2,563,904 missing-tag entries and a successful Parquet round trip. Descriptive generation and model fitting completed; five published benchmark comparisons passed and all models converged. Five existing versus newly generated tables (metrics, benchmarks, adjusted estimates, sensitivity and coefficients) matched using `pandas.testing.assert_frame_equal` with numerical tolerance 1e-7. A Matplotlib font-cache permission warning did not prevent output generation. The clean research suite ran 14 tests: 12 passed and two optional CSV checks were skipped because the CSV was not copied into the isolated workspace.

A separate ignored dashboard-only copy contained dashboard code, tests and four approved aggregate CSV inputs, with no `data/` directory. Its current dashboard suite ran 13 tests successfully under Streamlit 1.69.0; the local Streamlit health endpoint returned HTTP 200. After final chart changes, the dashboard and publication suite ran 15 tests successfully; its process exited zero but emitted a temporary-directory cleanup permission warning on exit. These results do not establish every interaction or assistive-technology behavior. The publication checker also verifies the proposed manifest independently.

The official Stata, CSV and codebook hashes remain respectively `4640B8D649A3AF3660FF8B8FA73329C1EB56AE651AD5377AE0970094085E5A72`, `D8F67A75F7E584CEC5ED34727F83369B964871E6C7CF311DDEBDE5C2F2A238C4` and `3C36FEFA06330C91FA946A94D61AB4906128B2EB2E26D233CFACE361CC769B2A`. Raw sources and scratch outputs are excluded from the proposed repository. A non-Windows host was unavailable; cross-platform execution and the Windows-specific browser capture helper on other operating systems remain unverified. The public README gives normal reproduction commands and distinguishes the aggregate-only dashboard from source-dependent research reproduction.
