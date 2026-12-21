from pathlib import Path

import pandas as pd

from .design import BLANK_MATCH_COLUMNS, LAYOUT_REQUIRED
from .design import condition_columns as _condition_columns
from .texts import warning_row

READINGS_REQUIRED = ["run_id", "well", "time_s", "signal"]
ID_COLUMNS = ["run_id", "well", "role", "sample_id", "blank_group", "enzyme", "enzyme_conc_unit"]
ROLES = ("sample", "blank")


def _read_table(path):
    path = Path(path)
    dtype = {c: str for c in ID_COLUMNS}
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=dtype)
    return pd.read_csv(path, dtype=dtype, encoding="utf-8-sig")


def read_readings(path):
    return _read_table(path)


def read_layout(path):
    layout = _read_table(path)
    layout.columns = [str(c).strip() for c in layout.columns]
    return layout


def _missing_columns(table, required, name):
    missing = [c for c in required if c not in table.columns]
    return [f"{name} is missing columns: {missing}"] if missing else []


def _check_readings(readings):
    problems = []
    for column in ("time_s", "signal"):
        numeric = pd.to_numeric(readings[column], errors="coerce")
        bad = readings.loc[numeric.isna(), ["run_id", "well", column]]
        if len(bad):
            problems.append(
                f"readings.{column} has {len(bad)} missing or non-numeric values, e.g. {bad.head(3).to_dict('records')}"
            )
    dup = readings.duplicated(["run_id", "well", "time_s"], keep=False)
    if dup.any():
        problems.append(f"readings has {int(dup.sum())} duplicated (run_id, well, time_s) rows")
    return problems


def _check_layout_rows(layout, x_factor):
    problems = []
    if layout.duplicated(["run_id", "well"]).any():
        problems.append("layout has duplicated (run_id, well)")
    bad_roles = set(layout["role"].dropna()) - set(ROLES)
    if bad_roles or layout["role"].isna().any():
        problems.append(f"layout.role must be one of {ROLES}, found: {sorted(bad_roles)}")
    samples = layout[layout["role"] == "sample"]
    required = ["sample_id", "replicate", "enzyme", "enzyme_conc", "enzyme_conc_unit", "blank_group", x_factor]
    for column in required:
        if column in samples.columns and samples[column].isna().any():
            problems.append(f"layout rows with role=sample have an empty {column}")
    if x_factor in layout.columns:
        non_numeric = pd.to_numeric(layout[x_factor], errors="coerce").isna() & layout[x_factor].notna()
        if non_numeric.any():
            problems.append(f"layout.{x_factor} contains non-numeric values")
    if layout.loc[layout["role"] == "blank", "blank_group"].isna().any():
        problems.append("layout rows with role=blank have an empty blank_group")
    return problems


def _check_wells(readings, layout):
    problems = []
    reading_wells = set(map(tuple, readings[["run_id", "well"]].drop_duplicates().to_numpy()))
    layout_wells = set(map(tuple, layout[["run_id", "well"]].to_numpy()))
    if reading_wells - layout_wells:
        problems.append(f"wells in readings are not registered in layout: {sorted(reading_wells - layout_wells)[:5]}")
    if layout_wells - reading_wells:
        problems.append(f"wells in layout have no readings: {sorted(layout_wells - reading_wells)[:5]}")
    return problems


def _check_blanks(layout):
    samples = layout[layout["role"] == "sample"]
    blanks = layout[layout["role"] == "blank"]
    missing = set(samples["blank_group"].dropna()) - set(blanks["blank_group"].dropna())
    problems = [f"blank_group referenced by samples has no blank wells: {sorted(missing)}"] if missing else []
    warnings = []
    for group, blank_rows in blanks.groupby("blank_group"):
        referencing = samples[samples["blank_group"] == group]
        pool = pd.concat([blank_rows, referencing])[BLANK_MATCH_COLUMNS].astype(str)
        if len(pool.drop_duplicates()) > 1:
            warnings.append(
                warning_row("blank_condition_mismatch", str(group), "w_blank_mismatch", columns=BLANK_MATCH_COLUMNS)
            )
    return problems, warnings


def _shortfalls(data, window_s, needed):
    rows = []
    for (run_id, well), group in data.groupby(["run_id", "well"]):
        times = group["t_rel_s"].sort_values().to_numpy()
        in_window = int((times <= window_s).sum()) if window_s is not None else len(times)
        if in_window < needed:
            required_window = float(times[needed - 1]) if len(times) >= needed else None
            rows.append(
                {
                    "well": f"{run_id}/{well}",
                    "in_window": in_window,
                    "total": len(times),
                    "required_window": required_window,
                }
            )
    return rows


def _describe(rows, with_window):
    shown = ", ".join(f"{r['well']} ({r['in_window']} points)" for r in rows[:5])
    return shown + (f" and others, {len(rows)} wells in total" if len(rows) > 5 else "")


def _check_feasibility(readings, layout, config):
    data = readings.assign(time_s=pd.to_numeric(readings["time_s"])).merge(
        layout[["run_id", "well", "role"]], on=["run_id", "well"]
    )
    data["t_rel_s"] = data["time_s"] - data.groupby(["run_id", "well"])["time_s"].transform("min")
    samples = data[data["role"] == "sample"]
    anomaly, a, b = config.anomaly, config.method_a, config.method_b
    problems = []

    short = _shortfalls(data, anomaly.window_s, 3)
    if short:
        problems.append(
            _window_message(
                "anomaly.window_s",
                anomaly.window_s,
                3,
                "anomaly detection needs at least 3 readings for the linear regression",
                short,
            )
        )
    needed = 2 * a.n_edge_points
    short = _shortfalls(samples, a.window_s, needed)
    if short:
        reason = (
            f"Method A uses the first {a.n_edge_points} and the last {a.n_edge_points} points without overlap "
            f"and needs at least {needed} readings"
        )
        problems.append(
            _window_message("method_a.window_s", a.window_s, needed, reason, short, "method_a.n_edge_points")
        )
    short = _shortfalls(samples, None, b.min_points)
    if short:
        fewest = min(r["total"] for r in short)
        problems.append(
            f"method_b.min_points={b.min_points} exceeds the total number of readings of some sample wells, "
            f"which cannot be fitted: {_describe(short, False)}. "
            f"Reduce method_b.min_points to at most {fewest}, or check whether readings are missing."
        )
    return problems


def _window_message(key, window_s, needed, reason, short, alt_key=None):
    message = f"Too few readings within {key}={window_s:g} s ({reason}). Affected: {_describe(short, True)}. "
    required = [r["required_window"] for r in short]
    if all(r is not None for r in required):
        message += f"Increase {key} to at least {max(required):g} s"
        message += f", or reduce {alt_key}." if alt_key else "."
    else:
        message += (
            f"Some wells have fewer than {needed} readings in total, which a larger window cannot fix; "
            "check readings or adjust the related parameters."
        )
    return message


def validate_inputs(readings, layout, config):
    problems = _missing_columns(readings, READINGS_REQUIRED, "readings")
    problems += _missing_columns(layout, LAYOUT_REQUIRED, "layout")
    x_factor = config.residual.x_factor
    if not problems and x_factor not in _condition_columns(layout):
        problems.append(f"residual.x_factor={x_factor} is not a condition column of layout")
    if problems:
        raise ValueError("input structure errors:\n" + "\n".join(problems))
    problems = _check_readings(readings) + _check_layout_rows(layout, x_factor) + _check_wells(readings, layout)
    blank_problems, warnings = _check_blanks(layout)
    problems += blank_problems
    if not problems:
        problems += _check_feasibility(readings, layout, config)
    if problems:
        raise ValueError("input data errors:\n" + "\n".join(problems))
    return warnings
