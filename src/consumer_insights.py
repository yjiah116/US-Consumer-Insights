"""Reproducible weighted descriptive research, with per-module validation."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/raw/public2025.dta'
OUT = ROOT / 'reports/consumer_insights'
SHA = '4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'
PRICE = {'INF3_a': 'Switched to cheaper products', 'INF3_b': 'Used less or stopped using products',
         'INF3_c': 'Reduced savings', 'INF3_d': 'Increased borrowing',
         'INF3_e': 'Delayed a major purchase', 'INF3_f': 'Worked more or got another job'}
REASONS = dict(zip([f'BNPL4_{c}' for c in 'abcdefg'], ['Avoid interest', 'Spread payments', 'Fixed number of payments', 'Convenience', 'Only way to afford', 'Only accepted payment method', 'Avoid credit card']))
CATEGORIES = dict(zip([f'BNPL6_{c}' for c in 'abcdefg'], ['Clothing or accessories', 'Groceries or food delivery', 'Travel', 'Furniture or appliances', 'Electronics', 'Medical or veterinary', 'Other']))
AGE = dict(enumerate(['18–24', '25–34', '35–44', '45–54', '55–64', '65–74', '75+'], 1))
INCOME = dict(enumerate(['Under $10,000', '$10,000–$24,999', '$25,000–$49,999', '$50,000–$74,999', '$75,000–$99,999', '$100,000–$149,999', '$150,000 or more'], 1))
FINANCIAL = {1:'Finding it difficult to get by', 2:'Just getting by', 3:'Doing okay', 4:'Living comfortably'}
REQUIRED = ['shedid','weight','ppagecat','ppinc7','B2','I20','I21_b','INF4','BNPL1','BNPL5','INF3_e_iflag'] + list(PRICE) + list(REASONS) + list(CATEGORIES)

def load():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError('Unexpected official source hash')
    with pd.io.stata.StataReader(str(SOURCE), convert_categoricals=False, convert_dates=False) as reader:
        # Restrict the analytical frame to the variables needed by these modules.
        # The local official source contains an unused free-text field that must
        # never enter research aggregates or the dashboard.
        frame = reader.read(columns=REQUIRED)
        labels = reader.value_labels()
        mapping = dict(zip(frame.columns, reader._lbllist))
    if len(frame) != 12934 or not frame.shedid.is_unique or not frame.weight.gt(0).all():
        raise ValueError('Respondent or weight validation failed')
    if not set(REQUIRED).issubset(frame.columns):
        raise ValueError('A required research variable is missing')
    rules = {**{x: {0,1} for x in list(PRICE)+list(REASONS)+list(CATEGORIES)+['BNPL1','INF3_e_iflag']},
             'ppagecat': set(AGE), 'ppinc7': set(INCOME), 'B2':set(FINANCIAL), 'I20':{1,2,3}, 'I21_b':{1,2,3}, 'INF4':{1,2,3,4,5}, 'BNPL5':set(range(1,8))}
    for col, allowed in rules.items():
        observed = set(frame[col].dropna().unique())
        if not observed.issubset(allowed):
            raise ValueError(f'Unexpected values in {col}: {observed-allowed}')
        if col != 'INF3_e_iflag' and col in mapping and mapping[col] in labels and not observed.issubset(labels[mapping[col]]):
            raise ValueError(f'Value-label discrepancy: {col}')
    for col in list(REASONS)+list(CATEGORIES):
        if not (frame[col].isna() == frame.BNPL1.eq(0)).all():
            raise ValueError(f'Unexpected eligibility in {col}')
    if frame.loc[frame.BNPL1.eq(0), 'BNPL5'].notna().any() or frame.loc[frame.BNPL1.eq(1), 'BNPL5'].isna().sum() != 69:
        raise ValueError('Unexpected BNPL5 eligibility or missingness')
    return frame

def estimate(data, variable, yes_codes, allowed, eligible, label, module, segment_type='Overall', segment='All adults'):
    pop = data.loc[eligible]
    valid = pop.loc[pop[variable].isin(allowed)]
    yes = valid[variable].isin(yes_codes)
    w = valid.weight
    n, n_yes = len(valid), int(yes.sum())
    effective = float(w.sum()**2/(w*w).sum()) if n else np.nan
    suppressed = n < 50 or n_yes < 30
    return {'module':module,'variable':variable,'metric':label,'segment_type':segment_type,'segment':segment,
            'eligible_n':len(pop),'valid_n':n,'missing_n':len(pop)-n,'yes_n':n_yes,
            'weight_denominator':float(w.sum()),'weight_numerator':float(w[yes].sum()),
            'weighted_percent': float(100*w[yes].sum()/w.sum()) if n and not suppressed else np.nan,
            'unweighted_percent':float(100*n_yes/n) if n and not suppressed else np.nan,
            'effective_n_weight_only':effective, 'suppressed':suppressed,
            'precision_flag': bool(effective < 50) if n else True}

def run():
    df = load()
    all_ = pd.Series(True,index=df.index)
    users = df.BNPL1.eq(1)
    specs = [(v,{1},{0,1},all_,label,'Price response') for v,label in PRICE.items()]
    specs += [('I21_b',{3},{1,2,3},all_,'Monthly spending increased','Spending'),
              ('I21_b',{2},{1,2,3},all_,'Monthly spending stayed the same','Spending'),
              ('I21_b',{1},{1,2,3},all_,'Monthly spending decreased','Spending'),
              ('I20',{3},{1,2,3},all_,'Spending exceeded income','Spending'),
              ('INF4',{1,2},{1,2,3,4,5},all_,'Price changes worsened finances','Spending'),
              ('BNPL1',{1},{0,1},all_,'Used BNPL in past year','BNPL adoption')]
    specs += [(v,{1},{0,1},users,label,'BNPL motivations') for v,label in REASONS.items()]
    specs += [(v,{1},{0,1},users,label,'BNPL purchase categories') for v,label in CATEGORIES.items()]
    specs += [('BNPL5',{i},set(range(1,8)),users,label,'BNPL most important reason') for i,label in enumerate(REASONS.values(),1)]
    records = []
    for var,yes,allowed,eligible,label,module in specs:
        records.append(estimate(df,var,yes,allowed,eligible,label,module))
        if module in ['Price response','Spending','BNPL adoption']:
            for col, mapping, name in [('ppagecat',AGE,'Age'),('ppinc7',INCOME,'Household income')]:
                for code, category in mapping.items():
                    records.append(estimate(df,var,yes,allowed,eligible & df[col].eq(code),label,module,name,category))
        if var in ['INF3_e','I21_b','I20']:
            for code, category in FINANCIAL.items():
                records.append(estimate(df,var,yes,allowed,eligible & df.B2.eq(code),label,module,'Financial well-being',category))
    table = pd.DataFrame(records)
    baselines = table[table.segment_type.eq('Overall')][['module','metric','weighted_percent']].rename(columns={'weighted_percent':'national_weighted_percent'})
    table = table.merge(baselines,on=['module','metric'],how='left',validate='many_to_one',sort=False)
    table['difference_from_national_pp'] = table.weighted_percent - table.national_weighted_percent
    # BNPL5 is an exhaustive single-choice distribution. A single hidden cell
    # can be recovered by subtraction, so suppress the next-smallest cell too.
    most_important = table.module.eq('BNPL most important reason') & table.segment_type.eq('Overall')
    if table.loc[most_important,'suppressed'].sum() == 1:
        candidates = table.loc[most_important & ~table.suppressed]
        second = candidates.yes_n.idxmin()
        table.loc[second,'suppressed'] = True
    hidden = table.suppressed
    protected = ['yes_n','weight_numerator','weighted_percent','unweighted_percent','national_weighted_percent','difference_from_national_pp']
    table.loc[hidden,protected] = np.nan
    OUT.mkdir(parents=True,exist_ok=True)
    table.to_csv(OUT/'metrics.csv',index=False)
    base = estimate(df,'INF3_e',{1},{0,1},all_,'Delay: all','Sensitivity')
    complete = estimate(df,'INF3_e',{1},{0,1},df.INF3_e_iflag.eq(0),'Delay: no imputed values','Sensitivity')
    sensitivity = [base,complete]
    for col,mapping,name in [('ppagecat',AGE,'Age'),('ppinc7',INCOME,'Household income')]:
        for code,category in mapping.items():
            for mode,mask in [('All',all_),('Excluding imputed',df.INF3_e_iflag.eq(0))]:
                result = estimate(df,'INF3_e',{1},{0,1},mask & df[col].eq(code),'Delay','Sensitivity',name,category)
                result['version']=mode
                sensitivity.append(result)
    pd.DataFrame(sensitivity).to_csv(OUT/'delay_sensitivity.csv',index=False)
    benchmark = []
    for variable, published in [('INF3_a',62),('INF3_b',60),('INF3_e',46),('INF3_c',41),('BNPL1',16)]:
        row = table[(table.variable==variable)&(table.segment_type=='Overall')].iloc[0]
        calculated = float(row.weighted_percent)
        benchmark.append({'variable':variable,'metric':row.metric,'published_percent':published,'calculated_percent':calculated,
                          'difference_percentage_points':calculated-published,'population':'All U.S. adult respondents',
                          'weight':'weight','status':'PASS' if abs(calculated-published)<0.5 else 'INVESTIGATE'})
    pd.DataFrame(benchmark).to_csv(OUT/'benchmarks.csv',index=False)
    plot = table[(table.module=='Price response') & (table.segment_type=='Overall')].sort_values('weighted_percent')
    fig = px.bar(plot,x='weighted_percent',y='metric',orientation='h',text=plot.weighted_percent.map(lambda x:f'{x:.1f}%'),
                 custom_data=['valid_n','yes_n','effective_n_weight_only'],title='Consumer responses to higher prices | U.S. adults, 2025')
    fig.update_traces(marker_color='#176b87',textposition='outside',hovertemplate='%{y}<br>Weighted: %{x:.1f}%<br>Valid n: %{customdata[0]}<br>Yes n: %{customdata[1]}<br>Weight-only effective n: %{customdata[2]:.0f}<extra></extra>')
    fig.update_layout(template='plotly_white',xaxis_title='Weighted share of adults (%)',yaxis_title='',xaxis_range=[0,75],
                      annotations=[dict(text='Source: Federal Reserve 2025 SHED. All adults; multiple actions allowed. Descriptive estimates; no significance tests.',xref='paper',yref='paper',x=0,y=-0.25,showarrow=False,font=dict(size=11))],margin=dict(l=240,b=105))
    fig.write_html(OUT/'price_responses.html',include_plotlyjs=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':300})
    fig2, ax = plt.subplots(figsize=(9,5.2),layout='constrained')
    bars=ax.barh(plot.metric,plot.weighted_percent,color='#176b87')
    ax.bar_label(bars,labels=[f'{x:.1f}%' for x in plot.weighted_percent],padding=4)
    ax.set_xlim(0,75); ax.set_xlabel('Weighted share of U.S. adults (%)')
    ax.set_title('Actions attributed to higher prices',loc='left',fontweight='bold')
    fig2.text(.02,.01,'2025 SHED | n = 12,934 | Multiple actions allowed | Federal Reserve',fontsize=8,color='#444444')
    fig2.savefig(OUT/'price_responses.png',bbox_inches='tight'); plt.close(fig2)
    delay = table[(table.variable=='INF3_e') & (table.segment_type=='Age') & (~table.suppressed)]
    fig3, ax = plt.subplots(figsize=(8,5),layout='constrained')
    bars = ax.barh(delay.segment,delay.weighted_percent,color='#176b87')
    ax.invert_yaxis(); ax.bar_label(bars,labels=[f'{x:.1f}%' for x in delay.weighted_percent],padding=4)
    ax.axvline(base['weighted_percent'],color='#bd6332',linestyle='--',label=f'Overall {base["weighted_percent"]:.1f}%')
    ax.legend(frameon=False); ax.set_xlim(0,70); ax.set_xlabel('Weighted share of adults (%)')
    ax.set_title('Purchase delay attributed to higher prices, by age',loc='left',fontweight='bold')
    fig3.text(.02,.01,'2025 SHED | All adults, subgroup n = 1,000–2,361 | No significance tests',fontsize=8,color='#444444')
    fig3.savefig(OUT/'delay_by_age.png',bbox_inches='tight'); plt.close(fig3)
    motivation = table[(table.module=='BNPL motivations') & (table.segment_type=='Overall')].sort_values('weighted_percent')
    bnpl = px.bar(motivation,x='weighted_percent',y='metric',orientation='h',text=motivation.weighted_percent.map(lambda x:f'{x:.1f}%'),custom_data=['valid_n','yes_n'],title='Reasons for using BNPL | Past-year users, 2025')
    bnpl.update_traces(marker_color='#176b87',textposition='outside',hovertemplate='%{y}<br>Weighted: %{x:.1f}%<br>Valid n: %{customdata[0]}<br>Yes n: %{customdata[1]}<extra></extra>')
    bnpl.update_layout(template='plotly_white',xaxis_title='Weighted share of BNPL users (%)',yaxis_title='',xaxis_range=[0,100],margin=dict(l=240,b=100),annotations=[dict(text='Source: Federal Reserve 2025 SHED | n = 2,004 BNPL users | Multiple reasons allowed',xref='paper',yref='paper',x=0,y=-0.22,showarrow=False)])
    bnpl.write_html(OUT/'bnpl_motivations.html',include_plotlyjs=True)
    print('Outputs:',OUT)
    print(table[table.segment_type=='Overall'][['module','variable','metric','eligible_n','valid_n','missing_n','weighted_percent']].to_string(index=False))
    print('SENSITIVITY',base['weighted_percent'],complete['weighted_percent'])
    print(pd.DataFrame(benchmark).to_string(index=False))

if __name__=='__main__':
    run()
