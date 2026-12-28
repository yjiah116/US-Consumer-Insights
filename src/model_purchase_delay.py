"""Association-focused weighted GLMs for reported price-related purchase delay."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
import plotly.express as px
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'data/raw/public2025.dta'
OUT = ROOT/'reports/advanced_analysis'
SHA = '4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'
AGE = {1:'18–24',2:'25–34',3:'35–44',4:'45–54',5:'55–64',6:'65–74',7:'75+'}
INCOME = {1:'Under $10,000',2:'$10,000–$24,999',3:'$25,000–$49,999',4:'$50,000–$74,999',5:'$75,000–$99,999',6:'$100,000–$149,999',7:'$150,000 or more'}
RULES = {'INF3_e':{0,1},'INF3_e_iflag':{0,1},'L0_b_iflag':{0,1},'EF1_iflag':{0,1},'B2_iflag':{0,1},'ppagecat':set(AGE),'ppinc7':set(INCOME),'ppeducat':{1,2,3,4},'ppemploy':{1,2,3},'L0_b':{0,1},'EF1':{0,1},'B2':{1,2,3,4}}
FORMULAS = {
 'M1 demographics': 'INF3_e ~ C(ppagecat, Treatment(reference=1)) + C(ppeducat, Treatment(reference=1))',
 'M2 economic and household': 'INF3_e ~ C(ppagecat, Treatment(reference=1)) + C(ppeducat, Treatment(reference=1)) + C(ppinc7, Treatment(reference=1)) + C(ppemploy, Treatment(reference=1)) + C(L0_b, Treatment(reference=0))',
 'M3 financial circumstances': 'INF3_e ~ C(ppagecat, Treatment(reference=1)) + C(ppeducat, Treatment(reference=1)) + C(ppinc7, Treatment(reference=1)) + C(ppemploy, Treatment(reference=1)) + C(L0_b, Treatment(reference=0)) + C(EF1, Treatment(reference=0)) + C(B2, Treatment(reference=1))',
}

def load():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest()!=SHA:
        raise ValueError('Unexpected source checksum')
    df=pd.read_stata(SOURCE,columns=['shedid','weight']+list(RULES),convert_categoricals=False)
    if len(df)!=12934 or not df.shedid.is_unique or not df.weight.gt(0).all():
        raise ValueError('Respondent or weight validation failed')
    for col, valid in RULES.items():
        if not set(df[col].dropna().unique()).issubset(valid):
            raise ValueError(f'Unexpected code in {col}')
    return df

def fit(data, formula, weighted=True):
    return smf.glm(formula,data=data,family=sm.families.Binomial(),freq_weights=data.weight if weighted else None,missing='raise').fit(maxiter=100)

def adjusted(model, frame, variable, categories, weighted=True):
    w=frame.weight.to_numpy() if weighted else np.ones(len(frame))
    rows=[]
    for value,label in categories.items():
        temp=frame.copy(); temp[variable]=value
        p=np.asarray(model.predict(temp))
        rows.append({'variable':variable,'code':value,'category':label,'adjusted_percent':float(np.average(p,weights=w)*100)})
    ref=rows[0]['adjusted_percent']
    for r in rows: r['difference_vs_reference_pp']=r['adjusted_percent']-ref
    return rows

def main():
    d=load(); OUT.mkdir(parents=True,exist_ok=True)
    complete=d.dropna(subset=list(RULES)+['weight']).copy()
    models={name:fit(complete,formula) for name,formula in FORMULAS.items()}
    for name,m in models.items():
        if not m.converged: raise RuntimeError(f'Model failed to converge: {name}')
    coef=[]
    for name,m in models.items():
        for term,value in m.params.items():
            coef.append({'model':name,'term':term,'log_odds':value,'odds_ratio':float(np.exp(value))})
    pd.DataFrame(coef).to_csv(OUT/'model_coefficients.csv',index=False)
    probs=[]
    for name,m in models.items():
        variables=[('ppagecat',AGE)] + ([('ppinc7',INCOME)] if name!='M1 demographics' else [])
        for var,cats in variables:
            for row in adjusted(m,complete,var,cats): row['model']=name; probs.append(row)
    pd.DataFrame(probs).to_csv(OUT/'adjusted_probabilities.csv',index=False)
    m=models['M3 financial circumstances']
    X=m.model.exog
    vifs=[{'term':name,'vif':float(variance_inflation_factor(X,i))} for i,name in enumerate(m.model.exog_names) if name!='Intercept']
    pd.DataFrame(vifs).to_csv(OUT/'vif.csv',index=False)
    inf=m.get_influence(observed=True)
    cooks=np.asarray(inf.cooks_distance[0]); hat=np.asarray(inf.hat_matrix_diag)
    pred=np.asarray(m.predict(complete))
    top=np.argsort(cooks)[-max(1,int(len(complete)*.01)):]
    mask=np.ones(len(complete),dtype=bool); mask[top]=False
    trim=fit(complete.loc[mask],FORMULAS['M3 financial circumstances'])
    unweighted=fit(complete,FORMULAS['M3 financial circumstances'],False)
    no_imp=complete.loc[complete.INF3_e_iflag.eq(0)]
    no_imp_model=fit(no_imp,FORMULAS['M3 financial circumstances'])
    no_any=complete.loc[complete[['INF3_e_iflag','L0_b_iflag','EF1_iflag','B2_iflag']].eq(0).all(axis=1)]
    no_any_model=fit(no_any,FORMULAS['M3 financial circumstances'])
    collapsed=complete.copy()
    collapsed['income4']=collapsed.ppinc7.map({1:1,2:1,3:2,4:3,5:3,6:4,7:4})
    collapse_formula=FORMULAS['M3 financial circumstances'].replace('C(ppinc7, Treatment(reference=1))','C(income4, Treatment(reference=1))')
    collapsed_model=fit(collapsed,collapse_formula)
    sensitivity=[]
    for name,model,frame,weighted in [('Main weighted',m,complete,True),('Unweighted',unweighted,complete,False),('Exclude imputed outcome',no_imp_model,no_imp,True),('Exclude flagged survey inputs',no_any_model,no_any,True),('Exclude top 1% Cook distance',trim,complete.loc[mask],True),('Collapsed income',collapsed_model,collapsed,True)]:
        if not model.converged: raise RuntimeError(f'Sensitivity model failed: {name}')
        for row in adjusted(model,frame,'ppagecat',AGE,weighted): row['scenario']=name; sensitivity.append(row)
        if name!='Collapsed income':
            for row in adjusted(model,frame,'ppinc7',INCOME,weighted): row['scenario']=name; sensitivity.append(row)
    pd.DataFrame(sensitivity).to_csv(OUT/'sensitivity.csv',index=False)
    diagnostics={'source_rows':len(d),'complete_cases':len(complete),'excluded_missing':len(d)-len(complete),
                 'outcome_imputed_included':int(complete.INF3_e_iflag.sum()),'model_converged':{name:bool(model.converged) for name,model in models.items()},
                 'exclude_any_flagged_n':len(no_any), 'flagged_survey_variables':['INF3_e','L0_b','EF1','B2'],
                 'weight_sum':float(complete.weight.sum()),'min_predicted':float(pred.min()),'max_predicted':float(pred.max()),
                 'predicted_below_0_05':int((pred<.05).sum()),'predicted_above_0_95':int((pred>.95).sum()),
                 'max_vif':max(v['vif'] for v in vifs),'max_cooks_distance':float(cooks.max()),
                 'cooks_over_4_over_n':int((cooks>4/len(complete)).sum()),'max_weighted_hat':float(hat.max()),
                 'minimum_observed_predictor_level_count':min(int(complete[c].value_counts().min()) for c in ['ppagecat','ppinc7','ppeducat','ppemploy','L0_b','EF1','B2']),
                 'minimum_age_income_cell_n':int(pd.crosstab(complete.ppagecat,complete.ppinc7).min().min()),
                 'sensitivity_top_cook_removed':int((~mask).sum()),'missing_data_note':'All model variables have complete released values; missing-data alternatives not estimable. Official imputation is separately checked for outcome.'}
    (OUT/'diagnostics.json').write_text(json.dumps(diagnostics,indent=2),encoding='utf-8')
    m3=pd.DataFrame(probs); m3=m3[m3.model=='M3 financial circumstances']
    fig=px.bar(m3,x='category',y='adjusted_percent',facet_col='variable',color='variable',text=m3.adjusted_percent.map(lambda x:f'{x:.1f}%'),title='Adjusted purchase-delay probabilities by age and income')
    fig.update_layout(template='plotly_white',showlegend=False,yaxis_title='Weighted standardized probability (%)',margin=dict(b=160),annotations=[*fig.layout.annotations,dict(text='Model 3; standardized over weighted sample. Descriptive associations, not causal effects; no design-adjusted intervals.',xref='paper',yref='paper',x=0,y=-.45,showarrow=False,font=dict(size=11))])
    fig.update_xaxes(tickangle=-40); fig.write_html(OUT/'adjusted_probabilities.html',include_plotlyjs=True)
    diff=px.bar(m3,x='category',y='difference_vs_reference_pp',facet_col='variable',color='variable',title='Adjusted probability differences versus reference groups')
    diff.update_layout(template='plotly_white',showlegend=False,yaxis_title='Difference in adjusted probability (percentage points)',margin=dict(b=160),annotations=[*diff.layout.annotations,dict(text='References: ages 18–24 and income under $10,000. Standardized contrasts; not causal marginal effects.',xref='paper',yref='paper',x=0,y=-.45,showarrow=False,font=dict(size=11))]); diff.update_xaxes(tickangle=-40); diff.write_html(OUT/'adjusted_differences.html',include_plotlyjs=True)
    age=m3[m3.variable=='ppagecat']; plt.rcParams.update({'savefig.dpi':300,'axes.spines.top':False,'axes.spines.right':False})
    f,ax=plt.subplots(figsize=(8,4.5),layout='constrained'); bars=ax.bar(age.category,age.adjusted_percent,color='#176b87'); ax.bar_label(bars,fmt='%.1f%%',padding=3); ax.set_ylim(0,70); ax.set_ylabel('Adjusted probability (%)'); ax.set_title('Adjusted purchase-delay probability by age',loc='left',fontweight='bold'); f.text(.01,-.07,'2025 SHED | Weighted model-standardized estimates | No causal inference',fontsize=8); f.savefig(OUT/'adjusted_age.png',bbox_inches='tight'); plt.close(f)
    print(json.dumps(diagnostics,indent=2)); print(m3.to_string(index=False)); print(pd.DataFrame(sensitivity).to_string(index=False))

if __name__=='__main__': main()
