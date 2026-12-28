"""Plotly components for precomputed research estimates."""
import pandas as pd
import plotly.graph_objects as go
import textwrap

TEAL = '#087c83'
NAVY = '#172c45'
MUTED = '#586b7c'

def bar_chart(rows, *, category='metric', value='weighted_percent', horizontal=True, national=None):
    if rows.empty:
        return go.Figure()
    subset = rows.copy()
    if 'suppressed' in subset:
        subset = subset.loc[~subset.suppressed.astype(bool)]
    subset = subset.dropna(subset=[value])
    custom = pd.DataFrame({
        'valid_n': subset.get('valid_n', pd.Series(['—'] * len(subset), index=subset.index)),
        'yes_n': subset.get('yes_n', pd.Series(['—'] * len(subset), index=subset.index)),
        'weight_denominator': subset.get('weight_denominator', pd.Series([0.] * len(subset), index=subset.index)),
    }).to_numpy()
    values = subset[value].astype(float)
    fig = go.Figure(go.Bar(
        x=values if horizontal else subset[category], y=subset[category] if horizontal else values,
        orientation='h' if horizontal else 'v', marker_color=TEAL,
        text=[f'{x:.1f}%' for x in values], textposition='outside', cliponaxis=False,
        customdata=custom,
        hovertemplate=('%{y}<br>Weighted: %{x:.1f}%<br>Valid n: %{customdata[0]:,.0f}<br>Yes n: %{customdata[1]:,.0f}<br>Weighted denominator: %{customdata[2]:,.1f}<extra></extra>' if horizontal else
                       '%{x}<br>Weighted: %{y:.1f}%<br>Valid n: %{customdata[0]:,.0f}<extra></extra>')))
    if national is not None:
        fig.add_vline(x=national, line_dash='dot', line_color='#b4752d', annotation_text='National', annotation_position='top')
    fig.update_layout(template='plotly_white', font=dict(family='Arial, sans-serif', color=NAVY, size=12),
                      margin=dict(l=12,r=45,t=30,b=30), height=max(300, 58*len(subset)+100),
                      showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    fig.update_xaxes(tickfont=dict(color=NAVY, size=13))
    fig.update_yaxes(tickfont=dict(color=NAVY, size=13))
    if horizontal:
        labels=['<br>'.join(textwrap.wrap(str(x),width=22,break_long_words=False,break_on_hyphens=False)) for x in subset[category]]
        fig.update_yaxes(autorange='reversed', title=None, showgrid=False, tickmode='array',tickvals=subset[category].tolist(),ticktext=labels,automargin=True)
        fig.update_xaxes(title='Weighted share (%)', range=[0,max(100, float(values.max())*1.15)] if len(values) else [0,100], gridcolor='#e5ecf0', zeroline=False)
    return fig

def comparison_chart(rows):
    fig=go.Figure()
    for label, col, color in [('Observed, weighted','weighted_percent','#93a8b5'),('Model-standardized','adjusted_percent',TEAL)]:
        fig.add_trace(go.Bar(name=label,x=rows[col],y=rows['category'],orientation='h',marker_color=color,
                             customdata=rows[['valid_n','weight_denominator']],
                             hovertemplate='%{y}<br>%{x:.1f}%<br>Observed subgroup n: %{customdata[0]:,.0f}<br>Observed weight sum: %{customdata[1]:,.1f}<extra>'+label+'</extra>'))
    fig.update_layout(barmode='group',template='plotly_white',font=dict(family='Arial, sans-serif',color=NAVY,size=12),
                      xaxis_title='Percentage',xaxis_range=[0,75],yaxis_title=None,height=480,
                      margin=dict(l=10,r=20,t=55,b=40),legend=dict(orientation='h',y=1.12),paper_bgcolor='rgba(0,0,0,0)')
    fig.update_xaxes(gridcolor='#e5ecf0',zeroline=False,tickfont=dict(color=NAVY,size=13))
    fig.update_yaxes(autorange='reversed',automargin=True,tickfont=dict(color=NAVY,size=13))
    return fig
