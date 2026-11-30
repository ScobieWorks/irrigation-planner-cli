# Irrigation Planner CLI

A small, offline command‑line tool that reads a **plots** CSV, a **crop‑parameters** JSON, and a **rainfall forecast** CSV to compute the cumulative irrigation volume required for each plot over the forecast period.

## Features

* Calculates daily water deficit per plot using the formula
  `deficit = max(0, target_pct - current_pct - rainfall_mm - evapotranspiration_mm)`.
* Sums deficits over all forecast days and converts the total deficit (mm) to liters
  using `volume = deficit_mm * area_m2 * 1e-3`.
* Prints a plain‑text table with `plot_id`, `total_area`, `total_deficit_mm`,
  `total_irrigation_liters`, and a `warning_flag` that is `True` if any day’s
  deficit exceeds a user‑supplied threshold.
* Optionally writes a JSON report file containing the same data.

## Installation

The project contains a single Python file `irrigation_planner_cli.py`.  No
installation is required – just run it with Python 3.11+.

```bash
python irrigation_planner_cli.py --plots plots.csv \
    --crop-params crop.json \
    --rainfall rainfall.csv \
    [--threshold 10] \
    [--output report.json]
```

## Input Formats

### Plots CSV

| Column | Type | Description |
|--------|------|-------------|
| plot_id | string | Identifier for the plot |
| area_m2 | float | Plot area in square metres |
| crop_type | string | Crop type key that must exist in the crop‑parameters JSON |
| current_moisture_pct | float | Current soil moisture as a percentage |
| target_moisture_pct | float | Desired soil moisture as a percentage |

### Crop Parameters JSON

A mapping from `crop_type` to an object with:

* `water_requirement_mm_per_day` – not used directly in the current formula but kept for future extensions.
* `evapotranspiration_rate_mm_per_day` – mm of water lost each day.

### Rainfall CSV

| Column | Type | Description |
|--------|------|-------------|
| date | string | ISO‑8601 date (e.g., `2023‑01‑01`). Only the order matters.
| rainfall_mm | float | Daily rainfall in millimetres.

## Example

```csv
# plots.csv
plot_id,area_m2,crop_type,current_moisture_pct,target_moisture_pct
P1,100,corn,30,50
```

```json
# crop.json
{
  "corn": {
    "water_requirement_mm_per_day": 10,
    "evapotranspiration_rate_mm_per_day": 2
  }
}
```

```csv
# rainfall.csv
date,rainfall_mm
2023-01-01,5
2023-01-02,3
```

Running the tool:

```bash
python irrigation_planner_cli.py \
  --plots plots.csv \
  --crop-params crop.json \
  --rainfall rainfall.csv \
  --threshold 10
```

Output:

```
plot_id   total_area   total_deficit_mm   total_irrigation_liters   warning_flag
P1          100.00              28.00                    2.80          True
```

The JSON report (if `--output report.json` is supplied) will contain the same data in a structured array.

## Testing

The test suite uses `unittest` and temporary directories.  Run it with:

```bash
python -m unittest discover -s tests -v
```

All tests are deterministic and do not touch the network or the host file system beyond the temporary directory.

---

**License**: This project is released under the MIT license.


## Installation

```bash
pip install git+https://github.com/ScobieWorks/irrigation-planner-cli.git
```


## Command-line usage

```bash
irrigation-planner-cli --help
```

## Limitations
<!-- generated-limitations:dbd3cff8d17539a9e8ca1f87c40e22dab377300924c9d8d79a18aa6907727a5e -->
- The text reader in `irrigation_planner_cli.py` uses UTF-8; supply UTF-8 text for that reading path.
<!-- /generated-limitations -->
