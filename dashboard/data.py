"""Validated aggregate-only data access for the consumer insights application."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports'
FILES = {
    'metrics': REPORTS / 'consumer_insights/metrics.csv',
    'benchmarks': REPORTS / 'consumer_insights/benchmarks.csv',
    'adjusted': REPORTS / 'advanced_analysis/adjusted_probabilities.csv',
    'sensitivity': REPORTS / 'advanced_analysis/sensitivity.csv',
    'trends': REPORTS / 'research_extension/shed_trends.csv',
    'income_blocks': REPORTS / 'research_extension/income_model_blocks.csv',
    'cpi': REPORTS / 'research_extension/cpi_context.csv',
    'rpp': REPORTS / 'research_extension/rpp_context.csv',
}
APPROVED_METRICS = {'INF3_a','INF3_b','INF3_c','INF3_d','INF3_e','INF3_f',
                    'I21_b','I20','INF4','BNPL1','BNPL5'} | {f'BNPL4_{c}' for c in 'abcdefg'} | {f'BNPL6_{c}' for c in 'abcdefg'}
APPROVED_MODELS = {'ppagecat','ppinc7'}
SCHEMAS = {
    'metrics': {'module','variable','metric','segment_type','segment','eligible_n','valid_n','missing_n','yes_n','weight_denominator','weight_numerator','weighted_percent','unweighted_percent','effective_n_weight_only','suppressed','precision_flag','national_weighted_percent','difference_from_national_pp'},
    'benchmarks': {'variable','metric','published_percent','calculated_percent','difference_percentage_points','population','weight','status'},
    'adjusted': {'variable','code','category','adjusted_percent','difference_vs_reference_pp','model'},
    'sensitivity': {'variable','code','category','adjusted_percent','difference_vs_reference_pp','scenario'},
    'trends': {'year','variable','metric','eligible_n','valid_n','missing_n','yes_n','weight_numerator','weight_denominator','effective_n_weight_only','weighted_percent','unweighted_percent','imputed_n','nonimputed_valid_n','nonimputed_weighted_percent','official_rounded_percent'},
    'income_blocks': {'model','n','low_income_percent','high_income_percent','high_minus_low_pp','standardization','converged'},
    'cpi': {'geography','series_id','year','month','cpi_index','source_value','seasonal_adjustment','base'},
    'rpp': {'geography','geography_type','geo_fips','year','rpp_all_items','base','table'},
}

def load_outputs():
    missing = [str(path.relative_to(ROOT)) for path in FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError('Missing research outputs: ' + ', '.join(missing) + '. Run the research analysis scripts described in README.md.')
    data = {key: pd.read_csv(path) for key, path in FILES.items()}
    expected = {'metrics': {'module','variable','metric','segment_type','segment','valid_n','eligible_n','missing_n','yes_n','weighted_percent','weight_denominator','effective_n_weight_only','suppressed'},
                'benchmarks': {'metric','published_percent','calculated_percent','status'},
                'adjusted': {'model','variable','category','adjusted_percent'},
                'sensitivity': {'scenario','variable','category','adjusted_percent'},
                'trends': SCHEMAS['trends'], 'income_blocks': SCHEMAS['income_blocks'],
                'cpi': SCHEMAS['cpi'], 'rpp': SCHEMAS['rpp']}
    for name, columns in expected.items():
        if set(data[name].columns) != SCHEMAS[name]:
            raise ValueError(f'{name} has an unexpected aggregate schema.')
        absent = columns - set(data[name].columns)
        if absent:
            raise ValueError(f'{name} is missing required fields: {sorted(absent)}')
    if len(data['benchmarks']) != 5 or not data['benchmarks'].status.eq('PASS').all():
        raise ValueError('One or more official benchmarks did not pass. Review the benchmark report before viewing results.')
    if not set(data['metrics'].variable.dropna()).issubset(APPROVED_METRICS):
        raise ValueError('Research aggregates contain a variable outside the approved publication-safe metric list.')
    for name in ('adjusted','sensitivity'):
        if not set(data[name].variable.dropna()).issubset(APPROVED_MODELS):
            raise ValueError(f'{name} contains an unsupported model variable.')
    metrics = data['metrics']
    if metrics.empty or metrics.variable.isna().any() or metrics.suppressed.dtype != bool:
        raise ValueError('Invalid metric identity or suppression flag.')
    numeric = ['eligible_n','valid_n','missing_n','yes_n','weight_denominator','weighted_percent']
    if not all(pd.api.types.is_numeric_dtype(metrics[col]) for col in numeric):
        raise ValueError('Aggregate counts, weights and percentages must be numeric.')
    if ((metrics[['eligible_n','valid_n','missing_n']] < 0).any().any() or
        not metrics.eligible_n.eq(metrics.valid_n + metrics.missing_n).all() or
        not np.isfinite(metrics.weight_denominator).all() or not metrics.weight_denominator.gt(0).all()):
        raise ValueError('Invalid eligibility or weighted denominator.')
    visible = metrics.loc[~metrics.suppressed]
    if (visible[['yes_n','weighted_percent']].isna().any().any() or
        not visible.yes_n.between(0, visible.valid_n).all() or
        not visible.weighted_percent.between(0,100).all()):
        raise ValueError('Invalid visible numerator or percentage.')
    suppressed = metrics.loc[metrics.suppressed]
    protected = ['yes_n','weight_numerator','weighted_percent','unweighted_percent','national_weighted_percent','difference_from_national_pp']
    if not set(protected).issubset(data['metrics'].columns) or suppressed[protected].notna().any().any():
        raise ValueError('Suppressed aggregates contain fields that must not be published.')
    trends=data['trends']
    pairs={(int(y),v) for y,v in zip(trends.year,trends.variable)}
    if len(trends)!=16 or pairs!={(y,v) for y in (2022,2023,2024,2025) for v in ('INF3_a','INF3_b','INF3_e','BNPL1')}:
        raise ValueError('Historical aggregates contain an unsupported year or variable.')
    if (not trends.eligible_n.eq(trends.valid_n+trends.missing_n).all() or not trends.yes_n.between(30,trends.valid_n).all()
        or not trends.weighted_percent.between(0,100).all() or not trends.weight_denominator.gt(0).all()
        or not trends.imputed_n.add(trends.nonimputed_valid_n).eq(trends.valid_n).all()
        or not trends.nonimputed_weighted_percent.between(0,100).all()
        or not np.allclose(trends.weighted_percent,100*trends.weight_numerator/trends.weight_denominator)
        or not trends.weighted_percent.round().eq(trends.official_rounded_percent).all()):
        raise ValueError('Historical aggregates have invalid denominators or values.')
    for var in ('INF3_a','INF3_b','INF3_e','BNPL1'):
        old=metrics[(metrics.variable==var)&(metrics.segment_type=='Overall')].iloc[0].weighted_percent
        new=trends[(trends.year==2025)&(trends.variable==var)].iloc[0].weighted_percent
        if abs(old-new)>1e-8: raise ValueError('Historical 2025 value does not match the existing analysis.')
    blocks=data['income_blocks']
    allowed={'M2 economic and household','M2 plus emergency funds','M2 plus financial well-being','M3 financial circumstances'}
    if len(blocks)!=4 or set(blocks.model)!=allowed or not blocks.n.eq(12934).all() or not blocks.converged.eq(True).all():
        raise ValueError('Income diagnostic model blocks are incomplete.')
    if not np.allclose(blocks.high_minus_low_pp,blocks.high_income_percent-blocks.low_income_percent):
        raise ValueError('Income diagnostic contrasts are inconsistent.')
    if not blocks.low_income_percent.between(0,100).all() or not blocks.high_income_percent.between(0,100).all():
        raise ValueError('Income diagnostic percentages are invalid.')
    cpi=data['cpi']; rpp=data['rpp']
    if (set(cpi.series_id)!={'CUUR0000SA0','CUURS35ASA0'} or cpi.duplicated(['series_id','year','month']).any()
        or not cpi.year.between(2022,2026).all() or not cpi.month.between(1,12).all()):
        raise ValueError('Unexpected CPI series or time period.')
    for series in ('CUUR0000SA0','CUURS35ASA0'):
        for year,month in ((2022,1),(2026,11)):
            row=cpi[(cpi.series_id==series)&(cpi.year==year)&(cpi.month==month)]
            if len(row)!=1 or pd.isna(row.iloc[0].cpi_index) or row.iloc[0].cpi_index<=0:
                raise ValueError('A required CPI endpoint is missing or invalid.')
    allowed_geo={'Arkansas','Virginia','Washington-Arlington-Alexandria, DC-VA-MD-WV (Metropolitan Statistical Area)'}
    if (len(rpp)!=12 or set(rpp.geography)!=allowed_geo or set(rpp.geography_type)!={'State','Metro'}
        or rpp.duplicated(['geography','year']).any() or not rpp.year.between(2022,2025).all()
        or not rpp.rpp_all_items.gt(0).all()):
        raise ValueError('Unexpected regional price data.')
    return data

def select_metric(metrics, variable, segment_type='Overall', segment=None, metric=None):
    result = metrics.loc[(metrics.variable == variable) & (metrics.segment_type == segment_type)]
    if segment is not None:
        result = result.loc[result.segment == segment]
    if metric is not None:
        result = result.loc[result.metric == metric]
    return result.copy()

def displayable(rows):
    """Respect the existing unweighted denominator and numerator rules."""
    if rows.empty:
        return rows.copy()
    good = (~rows.suppressed.astype(bool)) & rows.valid_n.ge(50) & rows.yes_n.ge(30)
    return rows.loc[good].copy()

def one_result(metrics, variable, *, segment_type='Overall', segment=None, metric=None):
    """Return one precomputed eligible result or reject ambiguous selections."""
    rows = select_metric(metrics, variable, segment_type, segment, metric)
    if len(rows) != 1:
        raise ValueError(f'Expected one available aggregate for {variable}; found {len(rows)}. Check the selected metric and population.')
    row = rows.iloc[0]
    if len(displayable(rows)) != 1 or pd.isna(row.weighted_percent):
        raise ValueError('This estimate is unavailable under the subgroup reporting rules.')
    return row

def model_comparison(data, model, variable):
    """Return model-standardized and matching unadjusted, single-dimension results."""
    adjusted = data['adjusted']
    rows = adjusted.loc[(adjusted.model == model) & (adjusted.variable == variable)].copy()
    if rows.empty:
        raise ValueError('This model does not contain the requested comparison.')
    dimension = {'ppagecat': 'Age', 'ppinc7': 'Household income'}.get(variable)
    if dimension is None:
        raise ValueError('Unsupported model comparison.')
    raw = displayable(select_metric(data['metrics'], 'INF3_e', dimension))
    merged = rows.merge(raw[['segment','weighted_percent','valid_n','weight_denominator']], left_on='category', right_on='segment', how='left', validate='one_to_one')
    if merged.weighted_percent.isna().any():
        raise ValueError('A matching publishable descriptive comparison is unavailable.')
    return merged
