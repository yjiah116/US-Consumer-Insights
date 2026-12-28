"""Create the English research report from the calculated metric tables."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports/consumer_insights'
t = pd.read_csv(OUT/'metrics.csv')
s = pd.read_csv(OUT/'delay_sensitivity.csv')
b = pd.read_csv(OUT/'benchmarks.csv')

def rows(df, cols):
    return '\n'.join('| ' + ' | '.join(str(row[c]) for c in cols) + ' |' for _,row in df.iterrows())

def fmt(x):
    return 'Suppressed' if pd.isna(x) else f'{x:.1f}%'

overall = t[t.segment_type.eq('Overall')].copy()
def metric(var, label=None):
    r=overall[overall.variable.eq(var)]
    if label is not None:
        r=r[r.metric.eq(label)]
    return float(r.iloc[0].weighted_percent)

def group_metric(var, dimension, category, label=None):
    r=t[(t.variable==var)&(t.segment_type==dimension)&(t.segment==category)]
    if label is not None:
        r=r[r.metric.eq(label)]
    return float(r.iloc[0].weighted_percent)

delay = t[(t.variable=='INF3_e') & t.segment_type.isin(['Age','Household income'])].copy()
delay['percent'] = delay.weighted_percent.map(fmt)
delay['difference'] = delay.difference_from_national_pp.map(lambda x:f'{x:+.1f} pp')
delay['effective'] = delay.effective_n_weight_only.map(lambda x:f'{x:.0f}')
sens=s[s.segment_type!='Overall'].pivot(index=['segment_type','segment'],columns='version',values='weighted_percent')
max_delta=(sens['All']-sens['Excluding imputed']).abs().max()
bench=b.copy()
bench['calculated']=bench.calculated_percent.map(lambda x:f'{x:.2f}%')
bench['published']=bench.published_percent.map(lambda x:f'{x:.0f}%')
bench['difference']=bench.difference_percentage_points.map(lambda x:f'{x:+.2f} pp')
bnpl=overall[overall.module.eq('BNPL motivations')].copy()
bnpl['percent']=bnpl.weighted_percent.map(fmt)
cats=overall[overall.module.eq('BNPL purchase categories')].copy()
cats['percent']=cats.weighted_percent.map(fmt)
report=f'''# U.S. Consumer Insights: Descriptive Research Report

## Executive summary

In the 2025 SHED, {metric('INF3_a'):.1f}% of U.S. adults reported switching to cheaper products and {metric('INF3_b'):.1f}% used less or stopped using products because of rising prices. {metric('INF3_e'):.1f}% reported delaying a major purchase for that reason. These are weighted, self-reported behaviors, not estimates of price elasticity. {metric('BNPL1'):.1f}% reported using Buy Now, Pay Later (BNPL) in the past year. These results suggest areas for retailer research; they do not establish the outcome of a marketing action.

## Objectives and methodology

The hypothetical retail client wants to understand price-driven adjustments, spending pressure, major-purchase delays, and payment preferences. This is independent secondary research using the Federal Reserve's 2025 SHED, fielded October 17–28, 2025 by Ipsos through its probability-based KnowledgePanel. The final sample is 12,934 adults. The dataset is weighted using the cross-sectional `weight`; eligible and valid unweighted counts and weighted denominators are in `metrics.csv`. Findings describe the U.S. adult population represented by the survey, not an individual retailer's customers. The project is not commissioned by or affiliated with Ipsos or the Federal Reserve.

Percentages for price actions, BNPL motivations and categories use separate yes/no items; respondents may report more than one action, reason or category, so their percentages do not add to 100%. `I21_b` compares total monthly spending with a year earlier, whereas `I20` compares spending and income in the prior month. No formal group comparisons or confidence intervals were calculated.

## Purchase postponement

Overall {metric('INF3_e'):.1f}% reported postponing a major purchase due to price increases (5,778 yes responses; unweighted n=12,934; no released missing values). The following table gives all published age and household-income categories; differences are percentage points from the {metric('INF3_e'):.1f}% overall weighted rate. Effective n is the weight-only Kish measure, not a design-based sample size.

| Segment | Category | Unweighted n | Weighted % | Difference from national | Weight-only effective n |
| --- | --- | ---: | ---: | ---: | ---: |
{rows(delay,['segment_type','segment','valid_n','percent','difference','effective'])}

The widest observed age gap is between 35–44 and 75+; the highest observed income-band rate is $25,000–$49,999 and the lowest is $150,000 or more. These are unadjusted descriptive contrasts, not tests of statistical significance. Excluding the 52 `INF3_e` imputed values changes the national estimate from {s.iloc[0].weighted_percent:.2f}% to {s.iloc[1].weighted_percent:.2f}% (absolute change {abs(s.iloc[0].weighted_percent-s.iloc[1].weighted_percent):.3f} percentage points); the largest absolute age or income group change is {max_delta:.2f} points. The descriptive direction and broad interpretation do not materially change at one-decimal precision for the national estimate; see `delay_sensitivity.csv` for every group.

**Retail implication:** investigate friction in high-ticket purchase journeys and test clearer value and timing information. Before changing promotion, measure purchase intent and actual outcomes among the retailer's own customers; national groups are not a customer-level targeting rule.

## Responses to rising prices

The most common of the six analyzed responses were switching to cheaper products ({metric('INF3_a'):.1f}%), using less or stopping use ({metric('INF3_b'):.1f}%), and delaying a major purchase ({metric('INF3_e'):.1f}%). Reduced savings was {metric('INF3_c'):.1f}%, working more or adding a job {metric('INF3_f'):.1f}%, and increased borrowing {metric('INF3_d'):.1f}%. Each denominator is all 12,934 adult respondents with a valid response. Switching to cheaper products was {group_metric('INF3_a','Age','25–34'):.1f}% among ages 25–34 and {group_metric('INF3_a','Age','75+'):.1f}% among ages 75+, and {group_metric('INF3_a','Household income','$10,000–$24,999'):.1f}% for the $10,000–$24,999 income band versus {group_metric('INF3_a','Household income','$150,000 or more'):.1f}% for $150,000 or more. Full age and income cuts are available in `metrics.csv`; these descriptive comparisons are not significance tests.

**Retail implication:** investigate whether shoppers understand lower-priced options and unit pricing. Before changing assortment or discount levels, validate category-specific shopping behavior, margin and competitive context through customer research or controlled tests.

## Household spending and affordability context

Compared with a year earlier, {metric('I21_b','Monthly spending increased'):.1f}% reported higher monthly spending, {metric('I21_b','Monthly spending stayed the same'):.1f}% about the same, and {metric('I21_b','Monthly spending decreased'):.1f}% lower. In the prior month, {metric('I20'):.1f}% said spending exceeded income. The share reporting higher spending was {group_metric('I21_b','Age','35–44','Monthly spending increased'):.1f}% among ages 35–44 and {group_metric('I21_b','Age','18–24','Monthly spending increased'):.1f}% among ages 18–24; it was {group_metric('I21_b','Household income','Under $10,000','Monthly spending increased'):.1f}% for income under $10,000 and {group_metric('I21_b','Household income','$10,000–$24,999','Monthly spending increased'):.1f}% for $10,000–$24,999. These items use all adults (n=12,934), with full age and income breakdowns in the tables. Among adults finding it difficult to get by, {group_metric('INF3_e','Financial well-being','Finding it difficult to get by'):.1f}% reported a price-related purchase delay versus {group_metric('INF3_e','Financial well-being','Living comfortably'):.1f}% among those living comfortably; these measures are contemporaneous, so neither direction nor cause is established.

**Retail implication:** evaluate whether transparent total cost and flexible product choices address customer needs. Before acting, collect product-specific affordability evidence and assess impacts across customers rather than assuming financial circumstances from demographics.

## Buy Now, Pay Later

Past-year BNPL use was {metric('BNPL1'):.1f}% among all adults (n=12,934). The weighted rate was {group_metric('BNPL1','Age','25–34'):.1f}% for ages 25–34 and {group_metric('BNPL1','Age','75+'):.1f}% for ages 75+, and {group_metric('BNPL1','Household income','$25,000–$49,999'):.1f}% for income $25,000–$49,999 versus {group_metric('BNPL1','Household income','$150,000 or more'):.1f}% for $150,000 or more. Comparisons in `metrics.csv` are descriptive. Among BNPL users (n=2,004), motivations for the most recent BNPL purchase were:

| Reason (multiple answers possible) | Weighted share of users |
| --- | ---: |
{rows(bnpl,['metric','percent'])}

The same user base reported the following past-year purchase categories:

| Category (multiple answers possible) | Weighted share of users |
| --- | ---: |
{rows(cats,['metric','percent'])}

For the single most-important reason (`BNPL5`), there were 2,004 eligible users, 1,935 valid values and 69 missing values. Conditional display and auto-punching apply; the reason for individual missing values is not assumed. Among valid responses, spreading payments was {metric('BNPL5','Spread payments'):.1f}% and the only way to afford the purchase was {metric('BNPL5','Only way to afford'):.1f}%. One estimate failing the pre-specified n threshold and a second complementary category are suppressed in the output table to prevent recovery by subtraction from the complete distribution. Suppression is a reporting convention, not a confidentiality guarantee for the independently available official public-use data.

**Retail implication:** research transparent payment information and customer comprehension. Before changing payment options, evaluate fee exposure, affordability, consumer outcomes and business economics; do not target vulnerable consumers with harmful credit offers.

## Benchmark validation

The report's published whole-percent benchmarks are compared with unrounded weighted estimates below. A pass means the estimate rounds to the published value; rounding differences in the last column are not a measure of error or uncertainty.

| Metric | Published | Calculated | Difference | Population | Weight | Status |
| --- | ---: | ---: | ---: | --- | --- | --- |
{rows(bench,['metric','published','calculated','difference','population','weight','status'])}

See [Federal Reserve Table 16](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-income-and-expenses.htm) and [Appendix B, BNPL1](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-b.htm). `benchmarks.csv` contains the numeric values.

## Limitations and further research

All data are self-reported and cross-sectional. Recall, coverage, nonresponse, imputation and measurement error remain possible. Weighting adjusts for observed population characteristics but does not remove all bias. Public data do not identify all survey-design details needed for full design-based variance estimation; weight-only effective n is not a substitute. No causal, inferential or predictive claims are made. Percentages reflect adults, not households, and income is a profile band. Follow up with category-specific qualitative research, customer transaction data, inclusive message testing and responsible payment-option evaluation. No advanced model or segmentation is included.

## Reproducibility and traceability

Use the [official codebook](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf) (PDF pages 55–59, 79–81, 98 and 100) and [questionnaire](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm). Run `python src/consumer_insights.py`, then `python src/write_consumer_report.py`, followed by `python -m unittest discover -s tests -p test_consumer_insights.py -v`. Each metric row records its source variable, question grouping, numerator, denominator, sample counts and weight-only effective n. `sql/purchase_delay.sql` supplies a validated SQLite example. Source and processed files are not published by this project.
'''
(OUT/'research_report.md').write_text(report,encoding='utf-8')
benchmark_report = '# Benchmark validation\n\nAll populations are U.S. adults; the cross-sectional weight is `weight`. Calculated percentages are compared with official published whole percentages.\n\n| Metric | Published | Calculated | Difference | Population | Weight | Status |\n| --- | ---: | ---: | ---: | --- | --- | --- |\n'+rows(bench,['metric','published','calculated','difference','population','weight','status'])+'\n\nSee sources and rounding interpretation in `research_report.md`.\n'
(OUT/'benchmark_report.md').write_text(benchmark_report,encoding='utf-8')
print('Report and benchmark report written.')
