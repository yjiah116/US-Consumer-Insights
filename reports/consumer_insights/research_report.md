# U.S. Consumer Insights: Descriptive Research Report

## Executive summary

In the 2025 SHED, 62.2% of U.S. adults reported switching to cheaper products and 59.7% used less or stopped using products because of rising prices. 45.6% reported delaying a major purchase for that reason. These are weighted, self-reported behaviors, not estimates of price elasticity. 16.5% reported using Buy Now, Pay Later (BNPL) in the past year. These results suggest areas for retailer research; they do not establish the outcome of a marketing action.

## Objectives and methodology

The hypothetical retail client wants to understand price-driven adjustments, spending pressure, major-purchase delays, and payment preferences. This is independent secondary research using the Federal Reserve's 2025 SHED, fielded October 17–28, 2025 by Ipsos through its probability-based KnowledgePanel. The final sample is 12,934 adults. The dataset is weighted using the cross-sectional `weight`; eligible and valid unweighted counts and weighted denominators are in `metrics.csv`. Findings describe the U.S. adult population represented by the survey, not an individual retailer's customers. The project is not commissioned by or affiliated with Ipsos or the Federal Reserve.

Percentages for price actions, BNPL motivations and categories use separate yes/no items; respondents may report more than one action, reason or category, so their percentages do not add to 100%. `I21_b` compares total monthly spending with a year earlier, whereas `I20` compares spending and income in the prior month. No formal group comparisons or confidence intervals were calculated.

## Purchase postponement

Overall 45.6% reported postponing a major purchase due to price increases (5,778 yes responses; unweighted n=12,934; no released missing values). The following table gives all published age and household-income categories; differences are percentage points from the 45.6% overall weighted rate. Effective n is the weight-only Kish measure, not a design-based sample size.

| Segment | Category | Unweighted n | Weighted % | Difference from national | Weight-only effective n |
| --- | --- | ---: | ---: | ---: | ---: |
| Age | 18–24 | 1000 | 48.9% | +3.3 pp | 876 |
| Age | 25–34 | 1886 | 52.7% | +7.1 pp | 1695 |
| Age | 35–44 | 2207 | 55.2% | +9.7 pp | 1991 |
| Age | 45–54 | 1839 | 52.2% | +6.6 pp | 1651 |
| Age | 55–64 | 2361 | 41.8% | -3.8 pp | 2127 |
| Age | 65–74 | 2254 | 32.2% | -13.4 pp | 2041 |
| Age | 75+ | 1387 | 24.9% | -20.7 pp | 1240 |
| Household income | Under $10,000 | 472 | 48.4% | +2.8 pp | 412 |
| Household income | $10,000–$24,999 | 1001 | 54.3% | +8.7 pp | 865 |
| Household income | $25,000–$49,999 | 1874 | 56.6% | +11.0 pp | 1623 |
| Household income | $50,000–$74,999 | 1897 | 47.5% | +1.9 pp | 1652 |
| Household income | $75,000–$99,999 | 1638 | 48.9% | +3.3 pp | 1432 |
| Household income | $100,000–$149,999 | 2418 | 44.9% | -0.7 pp | 2128 |
| Household income | $150,000 or more | 3634 | 37.4% | -8.2 pp | 3286 |

The widest observed age gap is between 35–44 and 75+; the highest observed income-band rate is $25,000–$49,999 and the lowest is $150,000 or more. These are unadjusted descriptive contrasts, not tests of statistical significance. Excluding the 52 `INF3_e` imputed values changes the national estimate from 45.59% to 45.58% (absolute change 0.007 percentage points); the largest absolute age or income group change is 0.30 points. The descriptive direction and broad interpretation do not materially change at one-decimal precision for the national estimate; see `delay_sensitivity.csv` for every group.

**Retail implication:** investigate friction in high-ticket purchase journeys and test clearer value and timing information. Before changing promotion, measure purchase intent and actual outcomes among the retailer's own customers; national groups are not a customer-level targeting rule.

## Responses to rising prices

The most common of the six analyzed responses were switching to cheaper products (62.2%), using less or stopping use (59.7%), and delaying a major purchase (45.6%). Reduced savings was 41.0%, working more or adding a job 17.0%, and increased borrowing 15.9%. Each denominator is all 12,934 adult respondents with a valid response. Switching to cheaper products was 68.4% among ages 25–34 and 47.3% among ages 75+, and 73.8% for the $10,000–$24,999 income band versus 53.1% for $150,000 or more. Full age and income cuts are available in `metrics.csv`; these descriptive comparisons are not significance tests.

**Retail implication:** investigate whether shoppers understand lower-priced options and unit pricing. Before changing assortment or discount levels, validate category-specific shopping behavior, margin and competitive context through customer research or controlled tests.

## Household spending and affordability context

Compared with a year earlier, 34.9% reported higher monthly spending, 54.3% about the same, and 10.8% lower. In the prior month, 18.5% said spending exceeded income. The share reporting higher spending was 39.2% among ages 35–44 and 29.4% among ages 18–24; it was 24.6% for income under $10,000 and 38.6% for $10,000–$24,999. These items use all adults (n=12,934), with full age and income breakdowns in the tables. Among adults finding it difficult to get by, 72.9% reported a price-related purchase delay versus 22.1% among those living comfortably; these measures are contemporaneous, so neither direction nor cause is established.

**Retail implication:** evaluate whether transparent total cost and flexible product choices address customer needs. Before acting, collect product-specific affordability evidence and assess impacts across customers rather than assuming financial circumstances from demographics.

## Buy Now, Pay Later

Past-year BNPL use was 16.5% among all adults (n=12,934). The weighted rate was 22.6% for ages 25–34 and 4.9% for ages 75+, and 23.5% for income $25,000–$49,999 versus 9.8% for $150,000 or more. Comparisons in `metrics.csv` are descriptive. Among BNPL users (n=2,004), motivations for the most recent BNPL purchase were:

| Reason (multiple answers possible) | Weighted share of users |
| --- | ---: |
| Avoid interest | 53.5% |
| Spread payments | 86.8% |
| Fixed number of payments | 49.2% |
| Convenience | 81.9% |
| Only way to afford | 58.7% |
| Only accepted payment method | 21.9% |
| Avoid credit card | 52.9% |

The same user base reported the following past-year purchase categories:

| Category (multiple answers possible) | Weighted share of users |
| --- | ---: |
| Clothing or accessories | 48.6% |
| Groceries or food delivery | 20.2% |
| Travel | 18.9% |
| Furniture or appliances | 26.4% |
| Electronics | 32.4% |
| Medical or veterinary | 7.9% |
| Other | 16.4% |

For the single most-important reason (`BNPL5`), there were 2,004 eligible users, 1,935 valid values and 69 missing values. Conditional display and auto-punching apply; the reason for individual missing values is not assumed. Among valid responses, spreading payments was 32.5% and the only way to afford the purchase was 30.3%. One estimate failing the pre-specified n threshold and a second complementary category are suppressed in the output table to prevent recovery by subtraction from the complete distribution. Suppression is a reporting convention, not a confidentiality guarantee for the independently available official public-use data.

**Retail implication:** research transparent payment information and customer comprehension. Before changing payment options, evaluate fee exposure, affordability, consumer outcomes and business economics; do not target vulnerable consumers with harmful credit offers.

## Benchmark validation

The report's published whole-percent benchmarks are compared with unrounded weighted estimates below. A pass means the estimate rounds to the published value; rounding differences in the last column are not a measure of error or uncertainty.

| Metric | Published | Calculated | Difference | Population | Weight | Status |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Switched to cheaper products | 62% | 62.23% | +0.23 pp | All U.S. adult respondents | weight | PASS |
| Used less or stopped using products | 60% | 59.71% | -0.29 pp | All U.S. adult respondents | weight | PASS |
| Delayed a major purchase | 46% | 45.59% | -0.41 pp | All U.S. adult respondents | weight | PASS |
| Reduced savings | 41% | 41.03% | +0.03 pp | All U.S. adult respondents | weight | PASS |
| Used BNPL in past year | 16% | 16.49% | +0.49 pp | All U.S. adult respondents | weight | PASS |

See [Federal Reserve Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) and [Appendix B, BNPL1](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-b.htm). `benchmarks.csv` contains the numeric values.

## Limitations and further research

All data are self-reported and cross-sectional. Recall, coverage, nonresponse, imputation and measurement error remain possible. Weighting adjusts for observed population characteristics but does not remove all bias. Public data do not identify all survey-design details needed for full design-based variance estimation; weight-only effective n is not a substitute. No causal, inferential or predictive claims are made. Percentages reflect adults, not households, and income is a profile band. Follow up with category-specific qualitative research, customer transaction data, inclusive message testing and responsible payment-option evaluation. No advanced model or segmentation is included.

## Reproducibility and traceability

Use the [official codebook](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf) (PDF pages 55–59, 79–81, 98 and 100) and [questionnaire](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm). Run `python src/consumer_insights.py`, then `python src/write_consumer_report.py`, followed by `python -m unittest discover -s tests -p test_consumer_insights.py -v`. Each metric row records its source variable, question grouping, numerator, denominator, sample counts and weight-only effective n. `sql/purchase_delay.sql` supplies a validated SQLite example. Source and processed files are not published by this project.
