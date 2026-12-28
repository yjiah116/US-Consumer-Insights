"""Check research denominators, output arithmetic, benchmarks and charts."""
import sqlite3
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/consumer_insights'

class ConsumerInsightsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = pd.read_csv(OUT / 'metrics.csv')

    def test_national_arithmetic_and_known_denominators(self):
        overall = self.metrics[self.metrics.segment_type.eq('Overall')]
        delay = overall[overall.variable.eq('INF3_e')].iloc[0]
        self.assertEqual((delay.eligible_n, delay.valid_n, delay.yes_n), (12934,12934,5778))
        self.assertAlmostEqual(delay.weighted_percent,100*delay.weight_numerator/delay.weight_denominator)
        most = overall[overall.module.eq('BNPL most important reason')]
        self.assertTrue(((most.eligible_n==2004)&(most.valid_n==1935)&(most.missing_n==69)).all())
        hidden=most[most.suppressed]
        self.assertEqual(len(hidden),2)
        self.assertTrue(hidden[['yes_n','weight_numerator','weighted_percent','unweighted_percent','national_weighted_percent','difference_from_national_pp']].isna().all().all())
        spending = overall[overall.variable.eq('I21_b')]
        self.assertAlmostEqual(spending.weighted_percent.sum(),100.0)

    def test_subgroup_accounting(self):
        for variable in ['INF3_e','BNPL1','INF3_a','I20']:
            for segment in ['Age','Household income']:
                rows = self.metrics[(self.metrics.variable==variable)&(self.metrics.segment_type==segment)]
                self.assertEqual(rows.valid_n.sum(),12934)
                national = self.metrics[(self.metrics.variable==variable)&(self.metrics.segment_type=='Overall')].iloc[0]
                self.assertEqual(rows.yes_n.sum(),national.yes_n)
                self.assertAlmostEqual(rows.weight_numerator.sum(),national.weight_numerator)

    def test_benchmarks_and_sensitivity(self):
        bench = pd.read_csv(OUT/'benchmarks.csv')
        self.assertEqual(len(bench),5)
        self.assertTrue(bench.status.eq('PASS').all())
        sensitivity = pd.read_csv(OUT/'delay_sensitivity.csv')
        self.assertEqual(sensitivity.iloc[0].eligible_n-sensitivity.iloc[1].eligible_n,52)

    def test_charts(self):
        for name in ['price_responses.html','bnpl_motivations.html']:
            self.assertIn('plotly', (OUT/name).read_text(encoding='utf-8').lower())
        for name in ['price_responses.png','delay_by_age.png']:
            self.assertEqual((OUT/name).read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_sql_agrees_with_pandas(self):
        source = pd.read_stata(ROOT/'data/raw/public2025.dta',columns=['ppagecat','weight','INF3_e'],convert_categoricals=False)
        with sqlite3.connect(':memory:') as conn:
            source.to_sql('survey',conn,index=False)
            sql = (ROOT/'sql/purchase_delay.sql').read_text(encoding='utf-8')
            rows = pd.read_sql_query(sql,conn)
        expected = self.metrics[(self.metrics.variable=='INF3_e')&(self.metrics.segment_type=='Age')]
        self.assertEqual(rows.unweighted_n.tolist(),expected.valid_n.tolist())
        for got,want in zip(rows.weighted_percent,expected.weighted_percent):
            self.assertAlmostEqual(got,want,places=8)

if __name__=='__main__':
    unittest.main()
