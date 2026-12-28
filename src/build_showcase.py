"""Build the independent research report and slides from approved aggregate data."""
from pathlib import Path
from datetime import datetime
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports'
CHARTS = OUT / 'showcase'
CHARTS.mkdir(parents=True, exist_ok=True)
metrics = pd.read_csv(OUT / 'consumer_insights/metrics.csv')
adjusted = pd.read_csv(OUT / 'advanced_analysis/adjusted_probabilities.csv')
trends = pd.read_csv(OUT / 'research_extension/shed_trends.csv')
blocks = pd.read_csv(OUT / 'research_extension/income_model_blocks.csv').set_index('model')
cpi = pd.read_csv(OUT / 'research_extension/cpi_context.csv')
rpp = pd.read_csv(OUT / 'research_extension/rpp_context.csv')
NAVY, TEAL, MUTED, PALE, GREY = '#172c45', '#087c83', '#536878', '#f2f6f7', '#8fa5b3'
AUTHOR = 'Yukari “Jiah” Teranishi'
DATE = 'December 28, 2026'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':NAVY,'axes.labelcolor':NAVY,
                     'xtick.color':NAVY,'ytick.color':NAVY,'font.size':12})

def result(var, dimension='Overall', segment=None, model=None, code=None):
    if model:
        d=adjusted[(adjusted.model==model)&(adjusted.variable==var)&(adjusted.code==code)]; col='adjusted_percent'
    else:
        d=metrics[(metrics.variable==var)&(metrics.segment_type==dimension)]; col='weighted_percent'
        if segment is not None: d=d[d.segment==segment]
    if len(d)!=1: raise ValueError(f'Ambiguous aggregate: {var}, {dimension}, {segment}')
    return float(d.iloc[0][col])

switch,less,delay,adoption=(result(x) for x in ['INF3_a','INF3_b','INF3_e','BNPL1'])
spread,afford=result('BNPL4_b'),result('BNPL4_e')
age_names=['18–24','25–34','35–44','45–54','55–64','65–74','75+']
age=[result('INF3_e','Age',x) for x in age_names]
age_counts=[int(metrics[(metrics.variable=='INF3_e')&(metrics.segment_type=='Age')&(metrics.segment==x)].iloc[0].valid_n) for x in age_names]
m2,m3='M2 economic and household','M3 financial circumstances'
adj=[result('ppagecat',model=m3,code=x) for x in (3,7)]
income=[(result('ppinc7',model=m2,code=1),result('ppinc7',model=m2,code=7)),
        (result('ppinc7',model=m3,code=1),result('ppinc7',model=m3,code=7))]
raw_gap=age[2]-age[6]; adjusted_gap=adj[0]-adj[1]
def historical(year,variable):
    row=trends[(trends.year==year)&(trends.variable==variable)]
    if len(row)!=1: raise ValueError('Missing historical estimate')
    return float(row.iloc[0].weighted_percent)
def cpi_change(series):
    x=cpi[cpi.series_id==series]
    a=x[(x.year==2022)&(x.month==1)].iloc[0].cpi_index
    b=x[(x.year==2026)&(x.month==11)].iloc[0].cpi_index
    return 100*(b/a-1)
def regional(name):
    x=rpp[(rpp.geography==name)&(rpp.year==2025)]
    if len(x)!=1: raise ValueError('Missing regional price level')
    return float(x.iloc[0].rpp_all_items)
us_cpi,metro_cpi=cpi_change('CUUR0000SA0'),cpi_change('CUURS35ASA0')
ar_rpp,va_rpp=regional('Arkansas'),regional('Virginia')
metro_rpp=regional('Washington-Arlington-Alexandria, DC-VA-MD-WV (Metropolitan Statistical Area)')
fund_gap=float(blocks.loc['M2 plus emergency funds','high_minus_low_pp'])
wellbeing_gap=float(blocks.loc['M2 plus financial well-being','high_minus_low_pp'])
assert abs(raw_gap-30.36624)<.01 and abs(adjusted_gap-16.96347)<.01

def chart(name,labels,groups,legend=None,limit=100):
    fig,ax=plt.subplots(figsize=(10,3.6),layout='constrained'); y=list(range(len(labels)))
    h=.68/len(groups)
    for j,values in enumerate(groups):
        bars=ax.barh([i+(j-(len(groups)-1)/2)*h for i in y],values,height=h,
                     color=[TEAL,GREY][j],label=legend[j] if legend else None)
        for b,v in zip(bars,values): ax.text(v+1,b.get_y()+b.get_height()/2,f'{v:.1f}%',va='center',fontsize=12,color=NAVY)
    ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlim(0,limit); ax.set_xlabel('Weighted percentage')
    ax.grid(axis='x',color='#e0e8eb'); ax.set_axisbelow(True)
    for spine in ax.spines.values(): spine.set_visible(False)
    if legend: ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,fontsize=10)
    path=CHARTS/name; fig.savefig(path,dpi=200,facecolor='white',bbox_inches='tight'); plt.close(fig)
    return path

price_chart=chart('price_responses.png',['Switched to cheaper products','Used less or stopped using','Delayed a major purchase'],[[switch,less,delay]])
age_chart=chart('age_comparison.png',['Ages 35–44','Ages 75+'],[[age[2],age[6]],adj],['Observed','Model-standardized'],70)
income_chart=chart('income_models.png',['M2: economic context','M3: plus financial circumstances'],[[income[0][0],income[1][0]],[income[0][1],income[1][1]]],['Under $10,000','$150,000 or more'],70)
bnpl_chart=chart('bnpl_reasons.png',['Spread payments','Only way to afford purchase'],[[spread,afford]])

# Letter-size editorial pages: body coordinates in figure fractions.
pdf_path=OUT/'executive_research_report.pdf'
def base(title,kicker=None):
    fig=plt.figure(figsize=(8.5,11),facecolor='white')
    fig.add_artist(plt.Line2D([.07,.93],[.955,.955],transform=fig.transFigure,color=TEAL,lw=2))
    fig.text(.07,.93,title,fontsize=22,fontweight='bold',va='top',color=NAVY)
    if kicker: fig.text(.07,.888,kicker,fontsize=10,color=MUTED,va='top')
    return fig
def para(fig,x,y,text,width=86,size=11.5,leading=.019,color=NAVY,weight='normal'):
    for line in textwrap.wrap(text,width=width,break_long_words=False,replace_whitespace=False):
        fig.text(x,y,line,fontsize=size,color=color,va='top',fontweight=weight); y-=leading
    return y
def sub(fig,x,y,text): fig.text(x,y,text,fontsize=13,fontweight='bold',color=NAVY,va='top')
def image(fig,path,rect):
    ax=fig.add_axes(rect); ax.imshow(plt.imread(path)); ax.axis('off')
def footer(fig,n):
    fig.text(.07,.035,'Federal Reserve SHED 2025 | Independent research',fontsize=8.5,color=MUTED)
    fig.text(.93,.035,f'{n} / 6',fontsize=8.5,color=MUTED,ha='right')
urls=['https://www.federalreserve.gov/consumerscommunities/shed_data.htm',
      'https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-description.htm',
      'https://www.bls.gov/news.release/archives/cpi_12102026.htm',
      'https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area',
      'https://doi.org/10.6028/NIST.SP.1181e2025',
      'https://www.consumerfinance.gov/ask-cfpb/what-is-a-buy-now-pay-later-bnpl-loan-en-2119/']
with PdfPages(pdf_path) as pdf:
    fig=base('U.S. Consumer Insights','PURCHASING BEHAVIOR UNDER PRICE PRESSURE')
    fig.text(.07,.825,AUTHOR,fontsize=12,color=NAVY,fontweight='bold')
    fig.text(.07,.802,f'Independent research  |  Prepared {DATE}',fontsize=10,color=MUTED)
    sub(fig,.07,.74,'Executive summary')
    para(fig,.07,.71,'Higher prices prompted several reported adjustments: consumers switched to cheaper products, used less, and postponed major purchases. Differences by age narrowed after model standardization; income comparisons changed direction across specifications. These findings frame questions for customer research, not proven business outcomes.',width=91)
    for x,v,label in [(.07,switch,'Switched to cheaper products'),(.37,less,'Used less or stopped using'),(.67,delay,'Postponed a major purchase')]:
        fig.text(x,.57,f'{v:.1f}%',fontsize=25,fontweight='bold',color=TEAL)
        para(fig,x,.53,label,width=26,size=9.5,leading=.016)
    sub(fig,.07,.45,'Research objective and context')
    para(fig,.07,.42,'This independent project asks how U.S. adults adjusted their purchasing and payment choices as prices rose. A hypothetical retailer can use the results to prioritize value discovery, high-ticket purchase journeys, and payment communication research.',width=91)
    sub(fig,.07,.30,'Survey and validation')
    para(fig,.07,.27,'The Federal Reserve surveyed 12,934 adults on October 17–28, 2025 through Ipsos KnowledgePanel. Percentages use the cross-sectional survey weight; counts are unweighted. Five published Federal Reserve benchmarks matched after rounding to whole percentages.',width=91)
    para(fig,.07,.16,'My interest began with product development and grew after moving from Arkansas to Northern Virginia in 2022. Marketing and business analytics helped me frame these questions for research.',width=91,size=10.5)
    footer(fig,1); pdf.savefig(fig); plt.close(fig)
    fig=base('Consumers adjusted to higher prices','REPORTED ACTIONS IN THE PREVIOUS 12 MONTHS')
    para(fig,.07,.84,'Switching to cheaper products and reducing product use were the most common actions among those analyzed. The same person could report multiple actions.',width=91)
    image(fig,price_chart,[.06,.44,.88,.35])
    fig.text(.08,.43,'All adults, valid n = 12,934 | Weighted percentages | Multiple responses allowed',fontsize=9,color=MUTED)
    sub(fig,.07,.37,'Business question')
    para(fig,.07,.34,'Can shoppers find lower-priced alternatives and compare unit prices? Test product discovery with category shoppers; measure correct discovery and comprehension. Monitor accessibility, satisfaction, margin, and product mix. The national survey does not test any retailer page.',width=91)
    para(fig,.07,.20,f'Across annual surveys, reduced or stopped use was {historical(2022,"INF3_b"):.1f}% in 2022 and {less:.1f}% in 2025; BNPL use was {historical(2022,"BNPL1"):.1f}% and {adoption:.1f}%. These are separate weighted estimates, not individual changes or significance tests. Officially imputed responses are retained.',width=91,size=10.5)
    footer(fig,2); pdf.savefig(fig); plt.close(fig)
    fig=base('Major purchases were postponed','AGE COMPARISONS ARE DESCRIPTIVE')
    para(fig,.07,.84,f'{delay:.1f}% reported delaying a major purchase because of higher prices: 5,778 yes responses among 12,934 valid respondents. The observed rate was {age[2]:.1f}% among ages 35–44 and {age[6]:.1f}% among ages 75+.',width=91)
    image(fig,age_chart,[.06,.42,.88,.36])
    fig.text(.08,.41,'Observed and full-model standardized rates | All adults | Weighted',fontsize=9,color=MUTED)
    para(fig,.07,.36,f'The difference based on unrounded estimates narrows from {raw_gap:.1f} to {adjusted_gap:.1f} percentage points. Standardization averages model predictions over the weighted sample; it does not identify a causal effect of age.',width=91)
    para(fig,.07,.25,'Business question: Where do high-ticket journeys stall? Interview recent purchasers and non-purchasers, then test total-cost comprehension. Monitor completion, returns, and recruitment bias. The survey does not identify a particular barrier.',width=91)
    footer(fig,3); pdf.savefig(fig); plt.close(fig)
    fig=base('Income comparisons depend on the model','MODEL-STANDARDIZED PURCHASE-DELAY PROBABILITIES')
    para(fig,.07,.84,'The comparison between the highest and lowest income groups changes direction when current financial circumstances are included. Neither model estimates the effect of changing income.',width=91)
    image(fig,income_chart,[.06,.46,.88,.32])
    fig.text(.08,.45,'M2 adds economic context; M3 adds current financial circumstances | Weighted sample',fontsize=9,color=MUTED)
    sub(fig,.07,.39,'Sensitivity and interpretation')
    para(fig,.07,.36,f'High minus low income is −12.4 points in M2; adding emergency funds alone gives {fund_gap:+.1f}, while adding financial well-being alone gives {wellbeing_gap:+.1f}. Imputation and influence checks are stress tests, not significance tests or causal explanations.',width=91)
    para(fig,.07,.24,'Business question: Which customer needs matter beyond broad demographic bands? Use interviews and a controlled message test. Measure comprehension and monitor fairness, conversion, and margin; do not target on an assumed causal income effect.',width=91)
    footer(fig,4); pdf.savefig(fig); plt.close(fig)
    fig=base('Payment choices need clear information','BUY NOW, PAY LATER (BNPL)')
    para(fig,.07,.84,f'{adoption:.1f}% of all adults reported BNPL use in the previous year. Among 2,004 past-year users, reasons below could be selected together.',width=91)
    image(fig,bnpl_chart,[.06,.48,.88,.30])
    fig.text(.08,.47,'Past-year BNPL users, valid n = 2,004 | Multiple responses allowed',fontsize=9,color=MUTED)
    para(fig,.07,.41,'For the most-important-reason item, 1,935 users had a valid recorded value and 69 had no recorded value. Some responses may be automatically populated under questionnaire routing; the reason for missingness is unknown.',width=91)
    para(fig,.07,.30,'Business question: Are payment schedules, fees, and alternatives understood? Test provider-specific terms with customers. Measure correct understanding and monitor complaints and missed payments where available. Avoid targeting based on assumed financial vulnerability.',width=91)
    footer(fig,5); pdf.savefig(fig); plt.close(fig)
    fig=base('Decisions, limitations, and sources','EVIDENCE FOR FURTHER RESEARCH')
    sub(fig,.07,.84,'Proposed sequence')
    para(fig,.07,.81,'Test value discovery, study major-purchase journeys, and test payment-term comprehension. Agree on samples, decision thresholds, and guardrails before testing.',width=91)
    sub(fig,.07,.72,'Separate price context')
    para(fig,.07,.69,f'Jan 2022–Nov 2026 CPI change: U.S. {us_cpi:.1f}%; Washington metro {metro_cpi:.1f}%. 2025 RPP levels (U.S.=100): Arkansas {ar_rpp:.1f}, Virginia {va_rpp:.1f}, Washington metro {metro_rpp:.1f}. CPI measures change; RPP compares levels. The metro overlaps Virginia.',width=91,size=10.5)
    sub(fig,.07,.59,'Limitations')
    para(fig,.07,.56,'Surveys are self-reported and cross-sectional; weighting does not remove all bias. Full design-adjusted model uncertainty is unavailable. Findings are not causal or specific to a retailer. This independent work was not commissioned or endorsed by the Federal Reserve, Ipsos, or a client.',width=91,size=10.5)
    sub(fig,.07,.43,'References')
    for i,label in enumerate(['Federal Reserve SHED data and codebook','Federal Reserve survey description','BLS CPI-U release','BEA regional price parities','NIST unit pricing guide','CFPB BNPL explainer']):
        fig.text(.07,.395-i*.025,label,fontsize=10,color=TEAL)
    para(fig,.07,.20,'Full methods and decision criteria are available in the technical appendix and business decision framework.',width=91,size=10.5)
    footer(fig,6); pdf.savefig(fig); plt.close(fig)

reader=PdfReader(pdf_path); writer=PdfWriter(); writer.append(reader)
writer.add_metadata({'/Title':'U.S. Consumer Insights: Purchasing Behavior Under Price Pressure', '/Author':AUTHOR})
for i,url in enumerate(urls):
    y=(.395-i*.025)*11*72
    writer.add_annotation(page_number=5,annotation=Link(rect=(39,y-3,380,y+12),url=url))
with pdf_path.open('wb') as f: writer.write(f)

# Slides use native, editable bars and text for readability at presentation size.
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
prs.core_properties.author=AUTHOR; prs.core_properties.last_modified_by=AUTHOR
prs.core_properties.title='U.S. Consumer Insights: Purchasing Behavior Under Price Pressure'
prs.core_properties.created=datetime(2026, 12, 28)
prs.core_properties.modified=datetime(2026, 12, 28)
def color(hexstr): return RGBColor.from_string(hexstr.strip('#'))
def box(sl,x,y,w,h,text,size=18,bold=False,ink=NAVY):
    sh=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=sh.text_frame
    tf.word_wrap=True; tf.margin_left=Pt(0); tf.margin_right=Pt(0); tf.margin_top=Pt(1); tf.margin_bottom=Pt(1)
    p=tf.paragraphs[0]; p.text=text; p.font.name='Arial'; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color(ink)
    return sh
def line(sl,x,y,w,ink=TEAL):
    sh=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(.025)); sh.fill.solid(); sh.fill.fore_color.rgb=color(ink); sh.line.fill.background()
    for effect in sh._element.xpath('./p:style/a:effectRef'): effect.set('idx','0')
def slide(title,sub='',foot='Source: Federal Reserve SHED 2025 | Weighted estimates'):
    sl=prs.slides.add_slide(prs.slide_layouts[6]); sl.background.fill.solid(); sl.background.fill.fore_color.rgb=color('#ffffff')
    line(sl,.68,.38,11.95); box(sl,.68,.57,12,.65,title,27,True)
    if sub: box(sl,.7,1.32,11.9,.65,sub,15,ink=MUTED)
    if 'Federal Reserve SHED' not in foot: foot='Federal Reserve SHED 2025 | '+foot
    source=box(sl,.7,7.05,11.8,.3,foot,10,ink=MUTED)
    if 'Federal Reserve SHED' in foot:
        run=source.text_frame.paragraphs[0].runs[0]
        run.hyperlink.address=urls[0]
        run.font.color.rgb=color(MUTED); run.font.underline=False
    box(sl,12.3,7.05,.4,.3,str(len(prs.slides)),10,ink=MUTED)
    return sl
def bar(sl,y,label,value,maxval=100,barx=4.3,width=6.6,ink=TEAL):
    box(sl,.8,y-.04,3.35,.35,label,16)
    sh=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(barx),Inches(y),Inches(width*value/maxval),Inches(.31))
    sh.fill.solid(); sh.fill.fore_color.rgb=color(ink); sh.line.fill.background()
    for effect in sh._element.xpath('./p:style/a:effectRef'): effect.set('idx','0')
    box(sl,barx+width*value/maxval+.12,y-.02,.95,.36,f'{value:.1f}%',15,True)
def textblock(sl,x,y,title,body,w=3.55):
    box(sl,x,y,w,.48,title,17,True); box(sl,x,y+.52,w,2.05,body,16)

s=slide('U.S. Consumer Insights','Purchasing behavior under price pressure',f'{AUTHOR} | Independent research | {DATE}')
box(s,.8,2.35,10.5,.7,'Research on consumer choices, price pressure, and payment behavior',25,True)
box(s,.8,3.55,9,.65,'Yukari “Jiah” Teranishi',22); box(s,.8,4.1,9,.5,'Independent research  |  Prepared December 2026',15,ink=MUTED)
s=slide('National survey evidence helps frame customer research','Business context and research questions', 'Independent secondary research | Hypothetical retail context')
textblock(s,.8,2.15,'Price response','How did adults change product use and purchasing when prices rose?')
textblock(s,4.95,2.15,'Purchase timing','Who reported delaying a major purchase, and how do comparisons change with model adjustment?')
textblock(s,9.1,2.15,'Payment choices','Why did past-year BNPL users report using these services?',3.3)
box(s,.8,5.55,11.6,.6,'Business use: design customer-specific research before changing a retail strategy.',17,True,TEAL)
box(s,.8,6.25,11.5,.35,'My interest grew from studying marketing and observing price differences after moving from Arkansas to Northern Virginia.',13,ink=MUTED)
s=slide('The analysis uses a weighted survey of 12,934 adults','Official Stata data; fielded October 17–28, 2025 through Ipsos KnowledgePanel')
textblock(s,.8,2.2,'Data quality','Original files preserved. CSV parsing issue documented. Five Federal Reserve benchmarks matched at published whole-percent rounding.')
textblock(s,4.95,2.2,'Analysis','Each year uses its cross-sectional weight; counts are unweighted. Official imputations are retained. Models report standardized probabilities and sensitivity checks.')
textblock(s,9.1,2.2,'Scope','Self-reported and cross-sectional. No fully design-adjusted model uncertainty; no causal claims.',3.3)
box(s,.8,5.1,11.7,.9,f'Price context: Jan 2022–Nov 2026 CPI change was {us_cpi:.1f}% in the U.S. and {metro_cpi:.1f}% in the multi-state Washington metro. 2025 RPP levels: Arkansas {ar_rpp:.1f}, Virginia {va_rpp:.1f}, metro {metro_rpp:.1f} (U.S.=100). CPI tracks change; RPP compares levels.',14)
box(s,.8,6.15,11.7,.35,'Sources: BLS CPI-U and BEA RPP. The metro overlaps Virginia and is not Northern Virginia alone.',11,ink=MUTED)
s=slide('Switching to cheaper products was the most common response','Separate price-response items; adults could report more than one action','All adults, valid n = 12,934 | Federal Reserve SHED 2025 | Weighted')
for y,lab,v in [(2.35,'Switched to cheaper products',switch),(3.25,'Used less or stopped using',less),(4.15,'Delayed a major purchase',delay)]: bar(s,y,lab,v)
box(s,.8,5.5,11,.6,'Business question: Can shoppers find and compare lower-priced alternatives?',17,True)
s=slide('Nearly half reported delaying a major purchase','Among all adults, because of higher prices in the previous year','INF3_e | Federal Reserve SHED 2025 | Weighted estimate; unweighted counts')
box(s,.85,2.15,4.2,1.3,f'{delay:.1f}%',53,True,TEAL); box(s,.87,3.55,4.5,.7,'5,778 yes / 12,934 valid',19,True)
box(s,5.65,2.35,6.4,2.0,'What this suggests\nStudy high-ticket journeys with recent purchasers and non-purchasers. The survey does not identify the reason for each delay.',19)
box(s,.85,5.55,11.4,.65,f'2022: {historical(2022,"INF3_e"):.1f}%  |  2025: {delay:.1f}%  ·  Separate weighted survey estimates; no significance claim.',17,True,TEAL)
s=slide('Purchase-delay rates vary by age','All seven age groups; differences are descriptive, not causal','INF3_e by ppagecat | Federal Reserve SHED 2025 | Weighted; group n varies')
for i,(label,value,n) in enumerate(zip(age_names,age,age_counts)): bar(s,1.98+i*.57,f'{label} (n={n:,})',value,maxval=70,barx=3.5,width=7)
box(s,.8,6.35,11.5,.42,f'Ages 35–44 vs 75+: {raw_gap:.1f} percentage points, calculated before rounding.',16,True)
s=slide('The age gap narrows after model standardization','Observed and model-standardized estimates for the same two age groups','Full model M3 | Standardized over weighted sample | No causal or significance claim')
for y,label,v in [(2.2,'35–44 observed',age[2]),(2.95,'35–44 standardized',adj[0]),(3.7,'75+ observed',age[6]),(4.45,'75+ standardized',adj[1])]:
    bar(s,y,label,v,maxval=70,ink=GREY if 'standardized' in label else TEAL)
box(s,.8,5.72,11.6,.5,f'Difference: {raw_gap:.1f} points observed; {adjusted_gap:.1f} points standardized (unrounded calculation).',17,True)
s=slide('Income comparisons reverse across model specifications','Standardized probabilities: under $10,000 versus $150,000 or more','M2: economic context | M3: M2 plus current financial circumstances')
for y,label,v in [(2.2,'M2: under $10,000',income[0][0]),(2.95,'M2: $150,000 or more',income[0][1]),(3.7,'M3: under $10,000',income[1][0]),(4.45,'M3: $150,000 or more',income[1][1])]: bar(s,y,label,v,maxval=70)
box(s,.8,5.75,11.8,.8,f'High minus low: M2 −12.4 pp; + emergency funds {fund_gap:+.1f} pp; + financial well-being {wellbeing_gap:+.1f} pp. These comparisons are not causal.',16,True)
s=slide('BNPL motivations must be read among users','16.5% of all adults used BNPL in the previous year','BNPL4 follow-ups: past-year users, n = 2,004 | Multiple responses allowed')
bar(s,2.4,'Spread payments',spread); bar(s,3.35,'Only way to afford purchase',afford)
box(s,.8,4.65,11.7,1.0,'Most-important reason: 1,935 valid recorded values; 69 missing. Some values may be automatically populated; the reason for missingness is unknown.',16)
box(s,.8,5.9,11.7,.4,f'All-adult BNPL use: {historical(2022,"BNPL1"):.1f}% in 2022; {adoption:.1f}% in 2025. Separate survey estimates.',15,True,TEAL)
s=slide('Each finding suggests a question to test','Proposed customer research; no experiment has been conducted','Federal Reserve SHED 2025 | National findings are not retailer-specific')
textblock(s,.8,2.05,'Value discovery','Test lower-priced option and unit-price discovery.\nKPI: correct discovery.\nRisk: product mix and margin.')
textblock(s,4.95,2.05,'Major purchases','Interview customers; test total-cost clarity.\nKPI: comprehension.\nRisk: recruitment bias.')
textblock(s,9.1,2.05,'Payment terms','Test schedules and fees.\nKPI: correct understanding.\nRisk: complaints and missed payments.',3.3)
box(s,.8,5.7,11.7,.5,'Agree on sample, decision thresholds, and guardrails before testing.',16,True,TEAL)
s=slide('Survey and model limitations shape interpretation','Observed associations are not causal effects','Federal Reserve SHED 2025 | Refer to technical appendix for full methods')
textblock(s,.8,2.15,'Survey','Self-reported, cross-sectional results. Weighting does not remove all bias.')
textblock(s,4.95,2.15,'Models','Full survey-design uncertainty unavailable. Some joint cells are sparse; estimates are specification-sensitive.')
textblock(s,9.1,2.15,'Sensitivity','Imputation and influence exclusions are stress tests, not significance tests.',3.3)
s=slide('Use these findings to design the next research step','Evidence, not a forecast of a retailer’s commercial outcomes',f'{AUTHOR} | Independent research | Federal Reserve SHED 2025')
box(s,.8,2.1,11.5,2.4,'1. Investigate value discovery and price comparison.\n2. Understand barriers to major purchases.\n3. Test clarity and safety of payment communication.',22)
box(s,.8,5.3,11.5,.9,'Portfolio: README, executive report, technical appendix, and interactive dashboard.',17,True)
prs.save(OUT/'consumer_insights_presentation.pptx')
print('Created 6 report pages, 12 distinct slides, and 4 aggregate charts.')
