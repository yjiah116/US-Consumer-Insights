"""Check showcase artifact structure and selected figures, without raw data."""
from pathlib import Path
import pandas as pd
from pypdf import PdfReader
from pptx import Presentation

ROOT=Path(__file__).resolve().parents[1]
metrics=pd.read_csv(ROOT/'reports/consumer_insights/metrics.csv')
adjusted=pd.read_csv(ROOT/'reports/advanced_analysis/adjusted_probabilities.csv')
sensitivity=pd.read_csv(ROOT/'reports/advanced_analysis/sensitivity.csv')
benchmarks=pd.read_csv(ROOT/'reports/consumer_insights/benchmarks.csv')
history=pd.read_csv(ROOT/'reports/research_extension/shed_trends.csv')
blocks=pd.read_csv(ROOT/'reports/research_extension/income_model_blocks.csv').set_index('model')
def value(var, group='Overall', segment=None):
    rows=metrics[(metrics.variable==var)&(metrics.segment_type==group)]
    if segment: rows=rows[rows.segment==segment]
    if len(rows)!=1: raise ValueError('Ambiguous aggregate')
    return float(rows.iloc[0].weighted_percent)
raw_gap=value('INF3_e','Age','35–44')-value('INF3_e','Age','75+')
full=adjusted[(adjusted.model=='M3 financial circumstances')&(adjusted.variable=='ppagecat')].set_index('code')
adjusted_gap=full.loc[3,'adjusted_percent']-full.loc[7,'adjusted_percent']
assert f'{raw_gap:.1f}'=='30.4' and f'{adjusted_gap:.1f}'=='17.0'
assert f"{value('BNPL4_b'):.1f}"=='86.8' and f"{value('BNPL4_e'):.1f}"=='58.7'
assert len(benchmarks)==5 and benchmarks.status.eq('PASS').all()
assert len(history)==16 and history.weighted_percent.round().eq(history.official_rounded_percent).all()
assert abs(blocks.loc['M2 plus financial well-being','high_minus_low_pp']-7.416294)<.001
base=sensitivity[sensitivity.scenario.eq('Main weighted')].set_index(['variable','code']).adjusted_percent
for scenario,expected in [('Exclude imputed outcome',.24),('Exclude top 1% Cook distance',3.21)]:
    alternate=sensitivity[sensitivity.scenario.eq(scenario)].set_index(['variable','code']).adjusted_percent
    assert round((base-alternate).abs().max(),2)==expected
pdf=PdfReader(ROOT/'reports/executive_research_report.pdf')
assert len(pdf.pages)==6
pdftext='\n'.join(page.extract_text() or '' for page in pdf.pages)
for phrase in ('Yukari','12,934','45.6%','16.5%','30.4','17.0','1,935','69','66.3%','59.7%','12.1%','19.5%','18.6%','86.1','99.3','107.7'):
    assert phrase in pdftext, f'PDF is missing {phrase}'
links=[a.get_object().get('/A',{}).get('/URI') for a in pdf.pages[-1].get('/Annots',[])]
assert len(links)==6 and all(str(x).startswith('https://') for x in links)
ppt=Presentation(ROOT/'reports/consumer_insights_presentation.pptx')
assert len(ppt.slides)==12
assert all(0<=s.left and 0<=s.top and s.left+s.width<=ppt.slide_width and s.top+s.height<=ppt.slide_height for slide in ppt.slides for s in slide.shapes)
text='\n'.join(shape.text for slide in ppt.slides for shape in slide.shapes if shape.has_text_frame)
for phrase in ('Yukari','12,934','45.6%','16.5%','30.4','17.0','1,935','69'):
    assert phrase in text, f'Presentation is missing {phrase}'
for var in ('INF3_a','INF3_b','BNPL4_b','BNPL4_e'):
    assert f'{value(var):.1f}%' in text, f'Presentation is missing the verified {var} value'
for phrase in ('49.3%','12.1%','19.5%','18.6%','86.1','99.3','107.7','+7.4'):
    assert phrase in text, f'Presentation is missing extension value {phrase}'
for category in ('18–24','25–34','35–44','45–54','55–64','65–74','75+'):
    assert f'{value("INF3_e", "Age", category):.1f}%' in text
    row=metrics[(metrics.variable=='INF3_e')&(metrics.segment_type=='Age')&(metrics.segment==category)].iloc[0]
    assert f'n={int(row.valid_n):,}' in text
for model in ('M2 economic and household','M3 financial circumstances'):
    for code in (1,7):
        a=adjusted[(adjusted.model==model)&(adjusted.variable=='ppinc7')&(adjusted.code==code)]
        assert len(a)==1 and f'{float(a.iloc[0].adjusted_percent):.1f}%' in text
assert any(rel.reltype.endswith('/hyperlink') for slide in ppt.slides for rel in slide.part.rels.values())
print('PASS: 6 PDF pages, 6 source links, 12 slides, slide bounds, selected values and age-gap rounding.')
