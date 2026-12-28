"""Checks on publication-safe extension aggregates and research denominators."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dashboard.data import load_outputs

class ExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data=load_outputs()

    def test_annual_estimates_and_benchmarks(self):
        d=self.data['trends']; self.assertEqual(len(d),16)
        self.assertTrue(d.eligible_n.eq(d.valid_n+d.missing_n).all())
        self.assertTrue(d.imputed_n.add(d.nonimputed_valid_n).eq(d.valid_n).all())
        self.assertEqual(int(d[(d.year==2025)&(d.variable=='INF3_e')].iloc[0].imputed_n),52)
        self.assertTrue(np.allclose(d.weighted_percent,100*d.weight_numerator/d.weight_denominator))
        self.assertTrue(d.weighted_percent.round().eq(d.official_rounded_percent).all())
        self.assertAlmostEqual(d[(d.year==2022)&(d.variable=='BNPL1')].iloc[0].weighted_percent,12.097794,places=5)

    def test_cpi_missing_and_regional_units(self):
        c=self.data['cpi']; gap=c[(c.series_id=='CUUR0000SA0')&(c.year==2025)&(c.month==10)]
        self.assertEqual(len(gap),1); self.assertTrue(pd.isna(gap.iloc[0].cpi_index))
        r=self.data['rpp']; self.assertEqual(len(r[r.year.eq(2025)]),3)
        self.assertAlmostEqual(r[(r.geography=='Arkansas')&(r.year==2025)].iloc[0].rpp_all_items,86.075)

    def test_model_blocks_and_suppression(self):
        b=self.data['income_blocks'].set_index('model')
        self.assertLess(b.loc['M2 plus emergency funds','high_minus_low_pp'],0)
        self.assertGreater(b.loc['M2 plus financial well-being','high_minus_low_pp'],0)
        d=pd.read_csv(ROOT/'reports/research_extension/income_group_distributions.csv')
        hidden=d[d.suppressed]; self.assertTrue(hidden[['category_n','weighted_percent']].isna().all().all())
        for _,group in d.groupby(['income_group','variable']):
            self.assertNotEqual(int(group.suppressed.sum()),1)

    def test_rejects_unapproved_historical_variable(self):
        original=pd.read_csv
        def fake(path,*args,**kwargs):
            frame=original(path,*args,**kwargs)
            if str(path).endswith('shed_trends.csv'): frame.loc[frame.index[0],'variable']='unapproved'
            return frame
        with patch('dashboard.data.pd.read_csv',side_effect=fake):
            with self.assertRaises(ValueError): load_outputs()

if __name__=='__main__': unittest.main()
