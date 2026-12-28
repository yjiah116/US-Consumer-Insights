import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dashboard.data import load_outputs, select_metric, displayable, one_result, model_comparison

class DashboardDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_outputs()

    def test_known_national_delay(self):
        row = select_metric(self.data['metrics'], 'INF3_e').iloc[0]
        self.assertEqual((row.valid_n, row.yes_n), (12934, 5778))
        self.assertAlmostEqual(row.weighted_percent, 45.5863739645)

    def test_filter_is_single_supported_dimension(self):
        rows = select_metric(self.data['metrics'], 'INF3_e', 'Age', '35–44')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows.iloc[0].valid_n, 2207)

    def test_suppression_and_missing_base(self):
        reasons = select_metric(self.data['metrics'], 'BNPL5')
        self.assertTrue(((reasons.eligible_n == 2004) & (reasons.valid_n == 1935) & (reasons.missing_n == 69)).all())
        self.assertLess(len(displayable(reasons)), len(reasons))

    def test_model_reference(self):
        data = self.data['adjusted']
        rows = data[(data.model == 'M3 financial circumstances') & (data.variable == 'ppagecat') & (data.code == 7)]
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows.iloc[0].adjusted_percent, 33.655087, places=5)

    def test_ambiguous_selection_and_unsupported_model_fail(self):
        with self.assertRaises(ValueError):
            one_result(self.data['metrics'], 'BNPL5')
        with self.assertRaises(ValueError):
            model_comparison(self.data, 'M1 demographics', 'ppinc7')

    def test_model_descriptive_alignment(self):
        result = model_comparison(self.data, 'M3 financial circumstances', 'ppagecat')
        self.assertEqual(len(result), 7)
        self.assertTrue(result.weighted_percent.notna().all())

    def test_published_suppression_is_not_single_cell_subtraction(self):
        reasons=select_metric(self.data['metrics'],'BNPL5')
        hidden=reasons[reasons.suppressed]
        self.assertGreaterEqual(len(hidden),2)
        cols=['yes_n','weight_numerator','weighted_percent','unweighted_percent','national_weighted_percent','difference_from_national_pp']
        self.assertTrue(hidden[cols].isna().all().all())
        self.assertEqual(len(displayable(reasons)),5)

    def test_rejects_unapproved_metric(self):
        original=pd.read_csv
        def fake(path,*args,**kwargs):
            frame=original(path,*args,**kwargs)
            if str(path).endswith('metrics.csv'):
                frame.loc[frame.index[0],'variable']='unapproved_field'
            return frame
        with patch('dashboard.data.pd.read_csv',side_effect=fake):
            with self.assertRaisesRegex(ValueError,'outside the approved'):
                load_outputs()

    def test_rejects_invalid_boundary_inputs(self):
        original = pd.read_csv
        for mutation in ('extra_column', 'bad_denominator', 'bad_percent', 'bad_flag', 'nonnumeric', 'empty_benchmarks'):
            with self.subTest(mutation=mutation):
                def fake(path, *args, **kwargs):
                    frame = original(path, *args, **kwargs)
                    if str(path).endswith('metrics.csv'):
                        if mutation == 'extra_column': frame['respondent_id'] = 1
                        if mutation == 'bad_denominator': frame.loc[0, 'valid_n'] = -1
                        if mutation == 'bad_percent': frame.loc[0, 'weighted_percent'] = 101
                        if mutation == 'bad_flag': frame['suppressed'] = 'False'
                        if mutation == 'nonnumeric': frame['valid_n'] = 'invalid'
                    if str(path).endswith('benchmarks.csv') and mutation == 'empty_benchmarks':
                        frame = frame.iloc[:0]
                    return frame
                with patch('dashboard.data.pd.read_csv', side_effect=fake):
                    with self.assertRaises(ValueError): load_outputs()

if __name__ == '__main__':
    unittest.main()
