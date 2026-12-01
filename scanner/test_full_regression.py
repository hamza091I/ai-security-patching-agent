import json
from pathlib import Path
from django.test import SimpleTestCase
from scanner.analysis.security_scanner import full_security_scan
class FullPositiveRegressionTests(SimpleTestCase):
    def test_original_20_benchmark_cases(self):
        cases=json.loads((Path(__file__).resolve().parent.parent/'benchmark-v0.json').read_text())
        for case in cases:
            filename='case.js' if case.get('language') in {'javascript','typescript'} else 'case.py'
            findings=full_security_scan(case['vulnerable_code'],filename)['all_findings']
            self.assertIn(case['expected']['cwe_id'],{f['cwe_id'] for f in findings},case['id'])
