"""Check model outputs and documented data accounting."""
import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/advanced_analysis'

class ModelOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.diag=json.loads((OUT/'diagnostics.json').read_text(encoding='utf-8'))
        cls.pred=pd.read_csv(OUT/'adjusted_probabilities.csv')

    def test_convergence_and_accounting(self):
        self.assertTrue(all(self.diag['model_converged'].values()))
        self.assertEqual((self.diag['source_rows'],self.diag['complete_cases'],self.diag['excluded_missing']),(12934,12934,0))
        self.assertEqual(self.diag['outcome_imputed_included'],52)

    def test_coefficients_and_adjusted_probabilities(self):
        coeff=pd.read_csv(OUT/'model_coefficients.csv')
        self.assertTrue(np.isfinite(coeff.log_odds).all())
        self.assertTrue(np.allclose(np.exp(coeff.log_odds),coeff.odds_ratio))
        self.assertTrue(self.pred.adjusted_percent.between(0,100).all())
        for _,g in self.pred.groupby(['model','variable']):
            self.assertAlmostEqual(g.iloc[0].difference_vs_reference_pp,0.0)

    def test_sensitivity_and_figures(self):
        sens=pd.read_csv(OUT/'sensitivity.csv')
        self.assertEqual(sens.scenario.nunique(),6)
        self.assertTrue(sens.adjusted_percent.between(0,100).all())
        for name in ['adjusted_probabilities.html','adjusted_differences.html']:
            self.assertIn('plotly',(OUT/name).read_text(encoding='utf-8').lower())
        self.assertEqual((OUT/'adjusted_age.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')

if __name__=='__main__': unittest.main()
