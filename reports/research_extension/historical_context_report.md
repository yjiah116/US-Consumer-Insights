# Consumer behavior and price context, 2022–2026

This extension keeps 2025 SHED as the primary survey and places its findings alongside separately weighted 2022–2024 SHED estimates and published BLS and BEA price measures. Sources refer to different populations, geographies and periods. They are not linked to individual survey respondents.

## Reported consumer behavior

| Weighted percentage of U.S. adults | 2022 | 2023 | 2024 | 2025 |
| --- | ---: | ---: | ---: | ---: |
| Switched to cheaper products because of price increases | 63.6% | 62.4% | 63.3% | 62.2% |
| Used less or stopped using because of price increases | 66.3% | 61.0% | 61.3% | 59.7% |
| Delayed a major purchase because of price increases | 49.3% | 47.8% | 46.4% | 45.6% |
| Used BNPL in the previous year | 12.1% | 13.6% | 14.7% | 16.5% |

Unweighted sample sizes are 11,667, 11,400, 12,295 and 12,934, respectively. Each year's positive cross-sectional `weight` was used separately. The three price actions are multiple-response questions; the percentages need not add to 100%. Each of the 16 values matches the corresponding Federal Reserve published whole-percent estimate. Released responses include officially imputed values: across these year-item combinations, 23 to 62 values were flagged. Excluding each item's flagged records changes its weighted estimate by at most 0.07 percentage points; this changes the eligible analysis population and is not a significance test. See [methodology and comparability](../../docs/extension_methodology.md) and [machine-readable results](shed_trends.csv).

These are repeated cross-sectional estimates, not evidence that the same individuals changed their behavior. Some panel members may appear in more than one year. No design-adjusted trend test or claim of statistical significance is made. A business might investigate whether customers can find acceptable lower-priced alternatives, but the survey does not identify the best price, product quality, customer retention or profit margin.

## Price changes over time: CPI

The BLS CPI-U all-items index for the U.S. city average increased from 281.148 in January 2022 to 336.040 in November 2026, a cumulative **19.5%** increase over those endpoints. The corresponding Washington-Arlington-Alexandria metropolitan index increased from 286.678 to 340.121, or **18.6%**, over the same endpoints. Both series are not seasonally adjusted and indexed to 1982–84=100. The metro series is published bimonthly, covers a multi-state area and is not a measure for Northern Virginia alone.

These percentages describe changes within each geography over time. CPI index levels from different areas must not be used to compare which area is more expensive. The October 2025 national survey-based CPI observation is unavailable because of the federal appropriations lapse; it is retained as missing and not interpolated. November 2026 was the latest available month in the retrieved official API response. [BLS CPI data](cpi_context.csv); [BLS local-index guidance](https://www.bls.gov/cpi/questions-and-answers.htm); [BLS October 2025 notice](https://www.bls.gov/cpi/notices/2026/12m-changes-202610.htm).

## Relative price levels: BEA Regional Price Parities

For 2025, BEA's all-items RPP is **86.1** for Arkansas, **99.3** for Virginia and **107.7** for the Washington-Arlington-Alexandria metropolitan area, with the U.S. average equal to 100. These are price levels relative to the national average in one year, not inflation rates. The metro includes parts of multiple jurisdictions and overlaps Virginia; it is not the same geographic unit as Northern Virginia or the state. Do not treat the three figures as mutually exclusive customer groups or as an estimate of any person's budget. [BEA RPP data](rpp_context.csv); [BEA methodology](https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area).

## Source and interpretation

The Federal Reserve's codebook items and published year comparisons were reviewed for wording, coding and population before comparison. The 2022 `INF3_b` label omits the word “products” that appears in later labels; the question still concerns using less or stopping use in response to price increases. A complete year-by-year review of questionnaire order and surrounding context has not been completed. A detailed comparison, version notes and known limitations are in [extension methodology](../../docs/extension_methodology.md). Source URLs, download timestamps, file sizes and SHA-256 checksums are in [source manifest](source_manifest.csv); raw files and respondent identifiers remain local.

The SHED survey is not designed to support representative state estimates, so no Arkansas or Virginia SHED result is reported. Economic context, observed behavior, business hypotheses and proposed customer research remain separate. No result establishes a causal relationship between regional prices, CPI and an individual's response.
