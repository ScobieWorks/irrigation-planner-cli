import unittest
import tempfile
import shutil
from pathlib import Path
import json
import io
from contextlib import redirect_stdout, redirect_stderr
import irrigation_planner_cli as cli

class TestIrrigationPlanner(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp_dir.name)
        self.plots_path = self.root / 'plots.csv'
        self.crop_path = self.root / 'crop.json'
        self.rain_path = self.root / 'rainfall.csv'
        self.output_path = self.root / 'report.json'

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_basic_calculation_and_warning(self):
        self.plots_path.write_text('plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct\nP1,100,corn,30,50\n', encoding='utf-8')
        self.crop_path.write_text(json.dumps({'corn': {'water_requirement_mm_per_day': 10, 'evapotranspiration_rate_mm_per_day': 2}}), encoding='utf-8')
        self.rain_path.write_text('date,rainfall_mm\n2023-01-01,5\n2023-01-02,3\n', encoding='utf-8')
        argv = ['--plots', str(self.plots_path), '--crop-params', str(self.crop_path), '--rainfall', str(self.rain_path), '--threshold', '10']
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            cli.main(argv)
        output = out.getvalue()
        self.assertIn('P1', output)
        self.assertIn('2.80', output)
        self.assertIn('True', output)

    def test_no_warning_when_threshold_high(self):
        self.plots_path.write_text('plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct\nP1,100,corn,30,50\n', encoding='utf-8')
        self.crop_path.write_text(json.dumps({'corn': {'water_requirement_mm_per_day': 10, 'evapotranspiration_rate_mm_per_day': 2}}), encoding='utf-8')
        self.rain_path.write_text('date,rainfall_mm\n2023-01-01,5\n2023-01-02,3\n', encoding='utf-8')
        argv = ['--plots', str(self.plots_path), '--crop-params', str(self.crop_path), '--rainfall', str(self.rain_path), '--threshold', '100']
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            cli.main(argv)
        output = out.getvalue()
        self.assertIn('False', output)

    def test_missing_crop_param_exits(self):
        self.plots_path.write_text('plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct\nP1,100,unknown,30,50\n', encoding='utf-8')
        self.crop_path.write_text(json.dumps({'corn': {'water_requirement_mm_per_day': 10, 'evapotranspiration_rate_mm_per_day': 2}}), encoding='utf-8')
        self.rain_path.write_text('date,rainfall_mm\n2023-01-01,5\n', encoding='utf-8')
        argv = ['--plots', str(self.plots_path), '--crop-params', str(self.crop_path), '--rainfall', str(self.rain_path)]
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as cm:
                cli.main(argv)
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("crop type 'unknown' not found", err.getvalue())

    def test_json_output(self):
        self.plots_path.write_text('plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct\nP1,100,corn,30,50\n', encoding='utf-8')
        self.crop_path.write_text(json.dumps({'corn': {'water_requirement_mm_per_day': 10, 'evapotranspiration_rate_mm_per_day': 2}}), encoding='utf-8')
        self.rain_path.write_text('date,rainfall_mm\n2023-01-01,5\n2023-01-02,3\n', encoding='utf-8')
        argv = ['--plots', str(self.plots_path), '--crop-params', str(self.crop_path), '--rainfall', str(self.rain_path), '--output', str(self.output_path)]
        cli.main(argv)
        report = json.loads(self.output_path.read_text(encoding='utf-8'))
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]['plot_id'], 'P1')
        self.assertAlmostEqual(report[0]['total_irrigation_liters'], 2.8)

    def test_empty_rainfall(self):
        self.plots_path.write_text('plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct\nP1,100,corn,30,50\n', encoding='utf-8')
        self.crop_path.write_text(json.dumps({'corn': {'water_requirement_mm_per_day': 10, 'evapotranspiration_rate_mm_per_day': 2}}), encoding='utf-8')
        self.rain_path.write_text('date,rainfall_mm\n', encoding='utf-8')
        argv = ['--plots', str(self.plots_path), '--crop-params', str(self.crop_path), '--rainfall', str(self.rain_path)]
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            cli.main(argv)
        output = out.getvalue()
        self.assertIn('0.00', output)
