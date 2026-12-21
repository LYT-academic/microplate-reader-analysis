import hashlib
import json
import platform
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy

from .config import load_config
from .design import IDENTITY_COLUMNS, attach_labels, condition_columns, group_columns, make_group_labels
from .diagnostics import collect_warnings
from .methods import method_a, method_b
from .plots import plot_all
from .preprocess import preprocess
from .report import write_report
from .residual import residual_activity, summarize
from .schema import read_layout, read_readings, validate_inputs


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _replicate_table(tidy, anomalies, layout, a_result, b_result):
    cond = condition_columns(layout)
    samples = tidy[tidy["role"] == "sample"][["run_id", "well", "sample_id", "replicate", "blank_group", *cond]]
    table = samples.drop_duplicates(["run_id", "well"]).merge(anomalies, on=["run_id", "well"], how="left")
    table = table.merge(a_result, on=["run_id", "well"], how="left").merge(b_result, on=["run_id", "well"], how="left")
    excluded = table["anomaly_flag"]
    table.loc[excluded, ["status_A", "status_B"]] = "excluded_anomaly"
    return table


def _write_run_info(out_dir, paths, config_path):
    info = {
        "inputs": {name: {"path": str(p), "sha256": _sha256(p)} for name, p in paths.items()},
        "config": Path(config_path).read_text(encoding="utf-8"),
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
    }
    (out_dir / "run_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    return info


def run_analysis(readings_path, layout_path, config_path, out_dir, make_figures):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    config = load_config(config_path)
    readings, layout = read_readings(readings_path), read_layout(layout_path)
    schema_warnings = validate_inputs(readings, layout, config)

    tidy, anomalies = preprocess(readings, layout, config)
    a_result, b_result = method_a(tidy, config.method_a), method_b(tidy, config.method_b)
    replicates = _replicate_table(tidy, anomalies, layout, a_result, b_result)

    x_col = config.residual.x_factor
    group_cols = group_columns(layout, x_col)
    labels = make_group_labels(replicates, group_cols)
    replicates = attach_labels(replicates, labels, group_cols)
    summary = attach_labels(summarize(replicates, group_cols, x_col), labels, group_cols)
    residual = residual_activity(summary, group_cols, config.residual)
    tidy_samples = attach_labels(tidy[tidy["role"] == "sample"], labels, group_cols)

    warnings = collect_warnings(schema_warnings, tidy, replicates, summary, residual, x_col)
    anomaly_report = anomalies.merge(layout[IDENTITY_COLUMNS], on=["run_id", "well"], how="left")

    tidy.to_csv(out_dir / "01_processed_readings.csv", index=False)
    anomaly_report.to_csv(out_dir / "02_anomaly_report.csv", index=False)
    warnings.to_csv(out_dir / "03_warnings.csv", index=False)
    replicates.to_csv(out_dir / "04_replicate_activity.csv", index=False)
    summary.to_csv(out_dir / "05_summary.csv", index=False)
    residual.to_csv(out_dir / "06_residual_activity.csv", index=False)
    run_info = _write_run_info(
        out_dir, {"readings": readings_path, "layout": layout_path, "config": config_path}, config_path
    )

    if make_figures:
        plot_all(tidy_samples, replicates, summary, residual, config, out_dir / "figures")
    results = {
        "tidy": tidy,
        "anomalies": anomalies,
        "anomaly_report": anomaly_report,
        "warnings": warnings,
        "replicates": replicates,
        "summary": summary,
        "residual": residual,
    }
    write_report(out_dir, config, run_info, results)
    return results
