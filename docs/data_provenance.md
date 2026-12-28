# Data source and provenance

The source is the Federal Reserve Board's 2025 Survey of Household Economics and Decisionmaking, collected by Ipsos using KnowledgePanel. Obtain the Stata dataset and codebook from https://www.federalreserve.gov/consumerscommunities/shed_data.htm. The Federal Reserve lists a December 8, 2026 update. The original CSV was separately checked against a fresh download; its parsing issue is documented in `csv_investigation.md`. The Stata source and its checksum are documented in `stata_validation.md`.

SHA-256, original and raw copy:

- `public2025.csv`: `D8F67A75F7E584CEC5ED34727F83369B964871E6C7CF311DDEBDE5C2F2A238C4`
- `SHED_2025codebook.pdf`: `3C36FEFA06330C91FA946A94D61AB4906128B2EB2E26D233CFACE361CC769B2A`

The codebook requests citation of Board of Governors of the Federal Reserve System, Survey of Household Economics and Decisionmaking [dataset] (2026), https://doi.org/10.17016/datasets.002.
