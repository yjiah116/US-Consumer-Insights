"""Research pages built solely from approved aggregate outputs."""
import inspect
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.charts import bar_chart, comparison_chart
from dashboard.data import select_metric, one_result, displayable, model_comparison

def intro(title, description):
    st.title(title)
    st.markdown(f'<p class="lede">{description}</p>', unsafe_allow_html=True)

def section(title, note=None):
    st.header(title)
    if note:
        st.caption(note)

def metric_value(row):
    return f"{row.weighted_percent:.1f}%"

def note(text):
    st.markdown(f'<div class="research-note">{text}</div>',unsafe_allow_html=True)

def accessible_table(table):
    """Render semantic, horizontally scrollable HTML instead of hover-only data."""
    markup=table.to_html(index=False,escape=True,border=0,classes='research-table',float_format=lambda x:f'{x:,.1f}')
    st.markdown('<div class="table-scroll" role="region" tabindex="0" aria-label="Data table; scroll horizontally to see all columns">'+markup+'</div>',unsafe_allow_html=True)

def show_plot(figure):
    """Support both the tested legacy and current Streamlit width APIs."""
    if 'width' in inspect.signature(st.plotly_chart).parameters:
        st.plotly_chart(figure,width='stretch')
    else:
        st.plotly_chart(figure,use_container_width=True)

def show_frame(table):
    if 'on_select' in inspect.signature(st.dataframe).parameters:
        st.dataframe(table,hide_index=True,width='stretch')
    else:
        st.dataframe(table,hide_index=True,use_container_width=True)

def plot_research(rows, *, category='metric', national=None):
    """Show the chart alongside a keyboard-accessible table of its data."""
    show_plot(bar_chart(rows,category=category,national=national))
    with st.expander('View chart data and denominators'):
        cols=[category,'eligible_n','valid_n','missing_n','yes_n','weighted_percent','weight_denominator','effective_n_weight_only']
        table=rows[cols].copy()
        table.columns=['Group or measure','Eligible n','Valid n','Missing n','Yes n','Weighted %','Weight sum','Weight-only effective n']
        accessible_table(table)

def overview(data):
    t=data['metrics']
    intro('A closer look at consumer decisions', 'How U.S. adults responded to rising prices, spending pressure and payment choices in 2025.')
    st.markdown('<div class="source-line">FEDERAL RESERVE SHED 2025 &nbsp; / &nbsp; 12,934 ADULTS &nbsp; / &nbsp; WEIGHTED ESTIMATES</div>',unsafe_allow_html=True)
    cards=[('Delayed a major purchase','INF3_e',None),('Switched to cheaper products','INF3_a',None),('Used less or stopped using','INF3_b',None),('Monthly spending increased','I21_b','Monthly spending increased'),('Spending exceeded income','I20',None),('Used Buy Now, Pay Later','BNPL1',None)]
    for start in (0,3):
        cols=st.columns(3)
        for col,(label,var,metric) in zip(cols,cards[start:start+3]):
            row=one_result(t,var,metric=metric)
            with col: st.metric(label,metric_value(row))
    st.divider()
    left,right=st.columns([1.7,1])
    with left:
        section('What consumers changed', 'Actions attributed to higher prices in the previous 12 months · multiple answers allowed')
        rows=displayable(t[(t.module=='Price response')&(t.segment_type=='Overall')]).sort_values('weighted_percent',ascending=False)
        plot_research(rows)
    with right:
        section('Reading the evidence')
        st.markdown('**Price responses are widespread.** Switching to cheaper products and using less were the most frequently reported actions among those analyzed.')
        st.markdown('**Purchase timing varies.** Reported delays differ across age and income groups. These are descriptive differences, not causal effects.')
        st.markdown('**Payment choices have context.** BNPL results use different eligible populations for adoption, motivations and purchase categories.')
        st.caption('Five published Federal Reserve benchmarks reproduced at whole-percent rounding.')
    note('Independent portfolio research. The Federal Reserve and Ipsos did not commission or endorse this application.')

def spending(data):
    t=data['metrics']; intro('Spending & price pressure','Explore reported responses to higher prices and changes in household spending.')
    switched=one_result(t,'INF3_a')
    st.markdown(f'**Business question:** Which adjustments should retailers investigate first?  \n**Finding:** {switched.weighted_percent:.1f}% reported switching to cheaper products; test value communication with your own customers.')
    section('Responses to higher prices','Each action is a separate yes/no item among all adults; percentages may sum above 100%.')
    rows=displayable(t[(t.module=='Price response')&(t.segment_type=='Overall')]).sort_values('weighted_percent',ascending=False)
    plot_research(rows)
    left,right=st.columns(2)
    with left:
        section('Monthly spending vs. a year earlier','All adults · n = 12,934 · weighted')
        rows=displayable(t[(t.variable=='I21_b')&(t.segment_type=='Overall')])
        plot_research(rows)
    with right:
        section('Spending and income','All adults · spending in the previous month')
        row=one_result(t,'I20'); st.metric('Spending exceeded income',metric_value(row))
        st.caption(f'Unweighted n = {int(row.valid_n):,} · weighted denominator = {row.weight_denominator:,.1f}')
        row=one_result(t,'INF4'); st.metric('Price changes worsened financial situation',metric_value(row))
    section('Compare a demographic dimension','Select one dimension. The original research does not support combined age × income filtering here.')
    dimension=st.radio('Comparison', ['Age','Household income'],horizontal=True,key='spend_dimension')
    metric=st.selectbox('Measure',['Monthly spending increased','Spending exceeded income'],key='spend_measure')
    var='I21_b' if metric=='Monthly spending increased' else 'I20'
    rows=displayable(select_metric(t,var,dimension,metric=metric))
    if rows.empty: st.info('No publishable estimates are available for this selection.')
    else: plot_research(rows,category='segment')
    section('Historical survey context','Each year uses its own cross-sectional weight and represents a separate annual estimate.')
    trend=data['trends']; options=list(dict.fromkeys(trend.metric))
    choice=st.selectbox('Historical survey measure',options,key='historical_measure')
    history=trend[trend.metric.eq(choice)].sort_values('year')
    fig=go.Figure(go.Scatter(x=history.year,y=history.weighted_percent,mode='lines+markers+text',
        text=history.weighted_percent.map(lambda x:f'{x:.1f}%'),textposition='top center',
        line=dict(color='#087c83',width=3),marker=dict(size=9),
        customdata=history.valid_n,hovertemplate='%{x}<br>Weighted: %{y:.1f}%<br>Valid n: %{customdata:,}<extra></extra>'))
    fig.update_layout(template='plotly_white',font=dict(color='#172c45',size=13),height=340,
        margin=dict(l=20,r=20,t=35,b=40),yaxis=dict(title='Weighted percentage',range=[0,100]),
        xaxis=dict(title='Survey year',tickmode='array',tickvals=[2022,2023,2024,2025]))
    show_plot(fig)
    with st.expander('View historical estimates and sample sizes'):
        table=history[['year','valid_n','yes_n','missing_n','imputed_n','weighted_percent','nonimputed_weighted_percent']].copy()
        table.columns=['Year','Valid n','Yes n','Missing n','Imputed n','Weighted %','Excluding imputed (%)']; accessible_table(table)
    st.caption('Repeated cross-sections may share panel members. Differences are descriptive; no trend significance test is shown. Price-response actions allow multiple answers.')
    section('Price context, measured separately','CPI tracks change over time within an area; regional price parities compare relative price levels in a single year.')
    cpi=data['cpi']; cpi_rows=[]
    for series,label in [('CUUR0000SA0','U.S. city average'),('CUURS35ASA0','Washington metropolitan area')]:
        d=cpi[cpi.series_id.eq(series)]
        first=d[(d.year==2022)&(d.month==1)].iloc[0].cpi_index
        last=d[(d.year==2026)&(d.month==11)].iloc[0].cpi_index
        cpi_rows.append({'Area':label,'Jan 2022 index':first,'Nov 2026 index':last,'Change within area (%)':100*(last/first-1)})
    accessible_table(pd.DataFrame(cpi_rows))
    st.caption('BLS CPI-U, all items, not seasonally adjusted. Compare changes within each area, not index levels between areas. The Washington series is bimonthly and covers a multi-state metro, not Northern Virginia alone. October 2025 U.S. CPI is unavailable; no missing value is interpolated.')
    rpp=data['rpp']; current=rpp[rpp.year.eq(2025)][['geography','geography_type','rpp_all_items']].copy()
    current.columns=['Area','Geography type','RPP index']; accessible_table(current)
    st.caption('BEA 2025 regional price parities: U.S. = 100. Virginia and the Washington metro overlap. These are price levels, not inflation rates or individual costs.')
    note('These self-reported changes do not measure price elasticity or establish why spending changed.')

def purchase(data):
    t=data['metrics']; total=one_result(t,'INF3_e')
    intro('Purchase behavior','Major purchases delayed because of price increases in the previous 12 months.')
    st.metric('National weighted estimate',metric_value(total),help='All eligible adults; 5,778 yes responses among 12,934 valid respondents.')
    st.markdown('**Business question:** Where do high-ticket purchase journeys create friction? Use these national comparisons to frame customer interviews—not to predict individual behavior.')
    section('Explore the comparison','Only one verified dimension can be selected at a time; estimates are not recalculated from respondent data.')
    dimension=st.radio('Compare by',['Age','Household income'],horizontal=True,key='purchase_dim')
    rows=displayable(select_metric(t,'INF3_e',dimension))
    if rows.empty:
        st.info('No publishable groups are available for this comparison.'); return
    group=st.selectbox('Inspect a group',['All groups']+rows.segment.tolist(),key='purchase_group')
    shown=rows if group=='All groups' else rows[rows.segment==group]
    plot_research(shown,category='segment',national=total.weighted_percent)
    if group!='All groups':
        row=one_result(t,'INF3_e',segment_type=dimension,segment=group)
        st.write(f'**{group}** · eligible n = {int(row.eligible_n):,} · valid n = {int(row.valid_n):,} · yes n = {int(row.yes_n):,} · weighted denominator = {row.weight_denominator:,.1f} · estimate = {row.weighted_percent:.1f}%')
    display=shown[['segment','valid_n','yes_n','weight_denominator','weighted_percent','difference_from_national_pp','effective_n_weight_only']].copy()
    display.columns=['Group','Valid n','Yes n','Weight sum','Weighted %','Difference vs national (pp)','Weight-only effective n']
    show_frame(display)
    note('Differences are descriptive. Weight-only effective sample size is not a full survey-design variance estimate. The national estimate changes from 45.59% to 45.58% when 52 imputed outcomes are excluded.')

def payments(data):
    t=data['metrics']; row=one_result(t,'BNPL1')
    intro('Payment insights','Buy Now, Pay Later adoption, motivations and purchase categories.')
    st.metric('Used BNPL in the past year',metric_value(row),help='Among all adults, unweighted n = 12,934.')
    spread=one_result(t,'BNPL4_b')
    st.markdown(f'**Business question:** Are payment choices clear and appropriate? Among past-year users, {spread.weighted_percent:.1f}% cited spreading payments as a reason; test understanding and fee exposure before changing terms.')
    st.caption('Adoption base: all adults · n = 12,934. Follow-up base: past-year BNPL users · n = 2,004.')
    dimension=st.radio('Compare adoption by',['Age','Household income'],horizontal=True,key='bnpl_dim')
    rows=displayable(select_metric(t,'BNPL1',dimension))
    plot_research(rows,category='segment',national=row.weighted_percent)
    tab1,tab2,tab3=st.tabs(['Motivations','Purchase categories','Most important reason'])
    with tab1:
        section('Why people used BNPL','Among users · n = 2,004 · multiple reasons could be selected')
        rows=displayable(t[(t.module=='BNPL motivations')&(t.segment_type=='Overall')]).sort_values('weighted_percent',ascending=False)
        plot_research(rows)
    with tab2:
        section('What people bought','Among users · n = 2,004 · multiple categories could be selected')
        rows=displayable(t[(t.module=='BNPL purchase categories')&(t.segment_type=='Overall')]).sort_values('weighted_percent',ascending=False)
        plot_research(rows)
    with tab3:
        section('Most important reason','2,004 eligible users · 1,935 valid values · 69 missing; reasons for missingness are not assumed')
        rows=displayable(t[(t.module=='BNPL most important reason')&(t.segment_type=='Overall')]).sort_values('weighted_percent',ascending=False)
        plot_research(rows)
        st.caption('Two categories are suppressed: one under the reporting rule and one complementary category to prevent recovery by subtraction. Some responses were automatically populated under questionnaire routing.')
    note('Payment findings support research into clear terms and consumer outcomes—not targeting financially vulnerable people with harmful credit products.')

def advanced(data):
    intro('Advanced analytics','Compare observed rates with model-standardized estimates of purchase postponement.')
    st.markdown('**Primary insight:** The age pattern remains visible after standardization, while the income comparison changes direction across model specifications. Neither comparison establishes cause and effect.')
    names={'Demographics':'M1 demographics','Demographics + economic context':'M2 economic and household','Full model + financial circumstances':'M3 financial circumstances'}
    model=st.selectbox('Model specification',list(names),index=2)
    choices=['Age'] if model=='Demographics' else ['Age','Household income']
    dimension=st.radio('Compare by',choices,horizontal=True,key='model_dim')
    var='ppagecat' if dimension=='Age' else 'ppinc7'
    rows=model_comparison(data,names[model],var)
    section('Observed and adjusted estimates','Observed: weighted subgroup rate. Adjusted: model predictions standardized over the weighted sample.')
    show_plot(comparison_chart(rows))
    accessible_table(rows[['category','valid_n','weight_denominator','weighted_percent','adjusted_percent']].rename(columns={'category':'Group','valid_n':'Observed n','weight_denominator':'Observed weight sum','weighted_percent':'Observed weighted %','adjusted_percent':'Model-standardized %'}))
    section('Specification matters')
    estimates=data['adjusted']
    def income_value(model, code):
        match=estimates[(estimates.model==model)&(estimates.variable=='ppinc7')&(estimates.code==code)]
        if len(match)!=1: raise ValueError('A required income comparison is unavailable.')
        return float(match.iloc[0].adjusted_percent)
    m2low=income_value('M2 economic and household',1); m2high=income_value('M2 economic and household',7)
    m3low=income_value('M3 financial circumstances',1); m3high=income_value('M3 financial circumstances',7)
    st.markdown(f'For income of $150,000 or more versus under $10,000, the model-standardized difference changes from **{m2high-m2low:+.1f} percentage points** in the economic-context model to **{m3high-m3low:+.1f} points** after adding current financial circumstances. This does not establish an effect of changing income.')
    section('Which model addition changes the comparison?','Same 12,934 respondents and weighted standardization population in each specification.')
    st.caption('On a narrow screen, scroll the table horizontally to see all columns.')
    blocks=data['income_blocks'][['model','low_income_percent','high_income_percent','high_minus_low_pp']].copy()
    blocks.columns=['Specification','Under $10,000 (%)','$150,000 or more (%)','High minus low (pp)']
    accessible_table(blocks)
    st.caption('Adding self-assessed financial well-being alone reverses the comparison; adding emergency funds alone narrows it. The measures are correlated and this does not identify a causal mechanism. Exact observed profiles often have no match across the extreme income groups; see the diagnostic report.')
    with st.expander('Sensitivity and model details'):
        sensitivity=data['sensitivity']
        main=sensitivity[sensitivity.scenario.eq('Main weighted')].set_index(['variable','code']).adjusted_percent
        flagged=sensitivity[sensitivity.scenario.eq('Exclude flagged survey inputs')].set_index(['variable','code']).adjusted_percent
        cooks=sensitivity[sensitivity.scenario.eq('Exclude top 1% Cook distance')].set_index(['variable','code']).adjusted_percent
        flagged_diff=(main-flagged).abs().max(); cooks_diff=(main-cooks).abs().max()
        st.markdown(f'All three models converged with 12,934 respondents. Excluding available imputation-flagged survey inputs changed displayed standardized probabilities by at most {flagged_diff:.2f} percentage points; excluding the 1% highest approximate Cook distances changed them by up to {cooks_diff:.2f} points. The smallest age × income cell contained 12 respondents, so no interaction was fitted.')
    note('Associations are not causal. Public design details were insufficient for fully design-adjusted uncertainty; no statistical significance is asserted. Standardization may involve combinations with limited support.')

def implications(data):
    intro('From evidence to questions','A decision-support framework—not a forecast of business outcomes.')
    t=data['metrics']
    switch=one_result(t,'INF3_a').weighted_percent; delay=one_result(t,'INF3_e').weighted_percent; spread=one_result(t,'BNPL4_b').weighted_percent
    cases=[('Cheaper alternatives',f'{switch:.1f}% of adults reported switching to cheaper products.','Can customers find and understand lower-priced options?','Test product discovery and unit-price clarity with a representative customer sample.','Product discovery, comprehension and margin','National survey behavior may not reflect a retailer’s categories or customers.'),('Purchase timing',f'{delay:.1f}% reported postponing a major purchase because of higher prices.','Where do customers encounter high-ticket purchase friction?','Study purchase journeys and test clear total-cost information.','Journey completion and comprehension','A reported delay is not evidence of the effect of a specific intervention.'),('Payment choices',f'{spread:.1f}% of BNPL users cited spreading payments among their reasons.','Are payment terms understandable and appropriate for customers?','Evaluate comprehension, fees and customer outcomes before changing payment options.','Understanding, complaints and payment outcomes','BNPL user responses are not representative of all adults; avoid harmful credit targeting.'),('Income interpretation','Income comparisons changed across model specifications.','Which customer needs exist beyond broad demographic bands?','Pair qualitative research with a controlled messaging experiment.','Comprehension and measured conversion, alongside fairness','The association is specification-sensitive and not causal.')]
    for title,evidence,question,test,kpi,limit in cases:
        st.header(title); st.markdown(f'**Evidence**  {evidence}  \n**Business question**  {question}  \n**Research or test**  {test}  \n**KPI**  {kpi}')
        st.caption('Limit: '+limit); st.divider()
    note('Each proposed action is a hypothesis to test. No revenue, conversion or satisfaction improvement is guaranteed.')

def methodology(data):
    intro('Research methodology','Source, population, validation and the limits of interpretation.')
    section('Survey and source')
    st.markdown('The Federal Reserve’s 2025 Survey of Household Economics and Decisionmaking was fielded October 17–28, 2025 by Ipsos using its probability-based KnowledgePanel. The final sample contains 12,934 U.S. adults. This is an independent portfolio project, not a Federal Reserve or Ipsos partnership.')
    st.markdown('[Official SHED data and codebook](https://www.federalreserve.gov/consumerscommunities/shed_data.htm) · [Survey description](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-description.htm)')
    section('Weights and denominators')
    st.markdown('The cross-sectional `weight` produces sample-weighted estimates. Unweighted n and weighted denominator are distinct. Some follow-up questions are asked only of eligible respondents. Estimates with unweighted valid n below 50 or yes n below 30 are suppressed.')
    section('Data integrity')
    st.markdown('The official CSV contained quoting issues. A separately downloaded official Stata file was used instead, checked against the codebook, and converted with numeric codes and missing tags preserved. The app reads validated aggregate outputs only.')
    section('Published benchmark checks','All five compare the same population and round to the published whole percentage.')
    b=data['benchmarks'][['metric','published_percent','calculated_percent','difference_percentage_points','status']].copy()
    b.columns=['Measure','Published %','Calculated %','Difference (pp)','Status']; show_frame(b)
    section('Missing values and model checks')
    st.markdown('Officially imputed values are retained in main estimates; 52 purchase-delay outcomes were imputed. The BNPL most-important-reason question has 2,004 eligible users, 1,935 valid values and 69 missing. The three models converged; alternate weighting, imputation and influence checks are documented in the research report.')
    note('The survey is cross-sectional and self-reported. Weighting does not remove all bias; subgroup differences are descriptive. Full complex-survey design information was not identified, so model uncertainty is not presented as design-adjusted.')
