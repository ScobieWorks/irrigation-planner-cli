#!/usr/bin/env python3
import argparse
import csv
import json
import sys
from pathlib import Path


def write_report(result_path, report):
    with open(result_path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)


def parse_plots(csv_path):
    plots = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                plot = {
                    "plot_id": row["plot_id"],
                    "area_m2": float(row["area_m2"]),
                    "crop_type": row["crop_type"],
                    "current_moisture_pct": float(row["current_moisture_pct"]),
                    "target_moisture_pct": float(row["target_moisture_pct"]),
                }
            except KeyError as e:
                raise ValueError(f"Missing column in plots CSV: {e}") from None
            plots.append(plot)
    return plots


def parse_crop_params(json_path):
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    return data


def parse_rainfall(csv_path):
    rainfall = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            date = row["date"]
            try:
                rainfall_mm = float(row["rainfall_mm"])
            except KeyError as e:
                raise ValueError(f"Missing column in rainfall CSV: {e}") from None
            rainfall[date] = rainfall_mm
    return rainfall


def compute_deficits(plots, crop_params, rainfall, threshold):
    results = []
    dates = sorted(rainfall.keys())
    for plot in plots:
        crop_type = plot["crop_type"]
        if crop_type not in crop_params:
            print(f"Error: crop type '{crop_type}' not found in crop parameters", file=sys.stderr)
            sys.exit(1)
        crop = crop_params[crop_type]
        evap = float(crop["evapotranspiration_rate_mm_per_day"])
        total_deficit = 0.0
        warning = False
        for date in dates:
            rainfall_mm = rainfall[date]
            deficit = plot["target_moisture_pct"] - plot["current_moisture_pct"] - rainfall_mm - evap
            if deficit < 0:
                deficit = 0.0
            if threshold is not None and deficit > threshold:
                warning = True
            total_deficit += deficit
        total_liters = total_deficit * plot["area_m2"] * 1e-3
        results.append({
            "plot_id": plot["plot_id"],
            "total_area": plot["area_m2"],
            "total_deficit_mm": total_deficit,
            "total_irrigation_liters": total_liters,
            "warning_flag": warning,
        })
    return results


def print_table(results):
    header = f"{'plot_id':<10} {'total_area':>10} {'total_deficit_mm':>18} {'total_irrigation_liters':>24} {'warning_flag':>12}"
    print(header)
    for r in results:
        print(f"{r['plot_id']:<10} {r['total_area']:>10.2f} {r['total_deficit_mm']:>18.2f} {r['total_irrigation_liters']:>24.2f} {str(r['warning_flag']):>12}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Irrigation Volume Planner")
    parser.add_argument("--plots", required=True, help="Path to plots CSV")
    parser.add_argument("--crop-params", required=True, help="Path to crop parameters JSON")
    parser.add_argument("--rainfall", required=True, help="Path to rainfall CSV")
    parser.add_argument("--threshold", type=float, default=None, help="Deficit threshold in mm for warning")
    parser.add_argument("--output", help="Path to JSON report file")
    args = parser.parse_args(argv)

    plots = parse_plots(args.plots)
    crop_params = parse_crop_params(args.crop_params)
    rainfall = parse_rainfall(args.rainfall)

    results = compute_deficits(plots, crop_params, rainfall, args.threshold)

    print_table(results)

    if args.output:
        write_report(args.output, results)

if __name__ == "__main__":
    main()
