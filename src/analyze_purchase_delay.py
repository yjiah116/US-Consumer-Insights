"""Reproduce 2025 weighted purchase-delay estimates from official Stata data."""
from pathlib import Path
import hashlib
import json
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/raw/public2025.dta'
EXPECTED = '4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
    raise ValueError('Official source checksum mismatch')
cols = ['shedid', 'weight', 'INF3_e', 'INF3_e_iflag', 'ppagecat', 'ppinc7']
df = pd.read_stata(SOURCE, columns=cols, convert_categoricals=False)
if len(df) != 12934 or not df.shedid.is_unique or not df.weight.gt(0).all():
    raise ValueError('Source shape, identifier, or weight validation failed')
if not df.INF3_e.dropna().isin([0, 1]).all():
    raise ValueError('Unexpected INF3_e response code')
age = {1: '18–24', 2: '25–34', 3: '35–44', 4: '45–54', 5: '55–64', 6: '65–74', 7: '75+'}
income = {1: 'Under $10,000', 2: '$10,000–$24,999', 3: '$25,000–$49,999', 4: '$50,000–$74,999', 5: '$75,000–$99,999', 6: '$100,000–$149,999', 7: '$150,000 or more'}
for col, mapping in [('ppagecat', age), ('ppinc7', income)]:
    if not df[col].dropna().isin(mapping).all():
        raise ValueError(f'Unexpected category in {col}')

def summarize(data):
    valid = data.loc[data.INF3_e.isin([0, 1])].copy()
    yes = valid.INF3_e.eq(1)
    w = valid.weight
    return {'eligible_n': int(len(data)), 'valid_n': int(len(valid)), 'missing_or_invalid_n': int(len(data)-len(valid)),
            'unweighted_yes_n': int(yes.sum()), 'unweighted_percent': 100*yes.mean(),
            'weighted_yes_sum': float(w[yes].sum()), 'weighted_denominator': float(w.sum()),
            'weighted_percent': float(100*w[yes].sum()/w.sum()),
            'effective_n_weight_only': float(w.sum()**2/(w*w).sum()),
            'imputed_n': int(valid.INF3_e_iflag.eq(1).sum())}

overall = summarize(df)
groups = []
for var, mapping, group_name in [('ppagecat', age, 'Age'), ('ppinc7', income, 'Household income')]:
    for code, label in mapping.items():
        subset = df.loc[df[var] == code]
        result = summarize(subset)
        result.update({'segment_type': group_name, 'code': code, 'segment': label,
                       'suppressed': result['valid_n'] < 50 or result['unweighted_yes_n'] < 30})
        groups.append(result)

output = ROOT / 'reports' / 'purchase_delay'
output.mkdir(parents=True, exist_ok=True)
(output / 'overall.json').write_text(json.dumps(overall, indent=2), encoding='utf-8')
table = pd.DataFrame(groups)
table.to_csv(output / 'subgroups.csv', index=False)
fig = make_subplots(rows=1, cols=2, subplot_titles=('By age', 'By household income'), horizontal_spacing=0.18)
for i, group in enumerate(['Age', 'Household income'], 1):
    part = table[(table.segment_type == group) & (~table.suppressed)]
    fig.add_trace(go.Bar(x=part.weighted_percent, y=part.segment, orientation='h', text=part.weighted_percent.map(lambda x: f'{x:.1f}%'),
                         textposition='outside', customdata=part[['valid_n', 'unweighted_yes_n', 'weighted_denominator']],
                         hovertemplate='%{y}<br>Weighted: %{x:.1f}%<br>Unweighted n: %{customdata[0]}<br>Yes n: %{customdata[1]}<br>Weight sum: %{customdata[2]:.2f}<extra></extra>',
                         marker_color='#176b87', showlegend=False), row=1, col=i)
    fig.update_yaxes(autorange='reversed', row=1, col=i)
    fig.update_xaxes(range=[0, 75], title_text='Weighted share (%)', row=1, col=i)
fig.update_layout(title=f'Purchase delay attributed to higher prices | U.S. adults, 2025<br><sup>Overall: {overall["weighted_percent"]:.1f}% weighted; survey responses from the prior 12 months</sup>',
                  template='plotly_white', height=530, width=1200, margin=dict(l=110, r=90, t=110, b=100),
                  annotations=[*fig.layout.annotations, dict(text='Source: Federal Reserve 2025 SHED · Weighted by cross-sectional weight · No causal or significance claims', x=0, y=-0.23, xref='paper', yref='paper', showarrow=False, font=dict(size=11, color='#52606d'))])
fig.write_html(output / 'purchase_delay.html', include_plotlyjs=True, full_html=True)
print(json.dumps(overall, indent=2))
print(table[['segment_type','segment','valid_n','unweighted_yes_n','weighted_percent','suppressed']].to_string(index=False))
