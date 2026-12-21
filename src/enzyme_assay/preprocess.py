import numpy as np
import pandas as pd
from scipy import stats

from .config import unit_factor


def build_tidy(readings, layout):
    tidy = readings.merge(layout, on=["run_id", "well"], how="left", validate="many_to_one")
    tidy["time_s"] = tidy["time_s"].astype(float)
    tidy["signal"] = tidy["signal"].astype(float)
    tidy = tidy.sort_values(["run_id", "well", "time_s"]).reset_index(drop=True)
    first = tidy.groupby(["run_id", "well"])["time_s"].transform("min")
    tidy["t_rel_s"] = tidy["time_s"] - first
    return tidy


def to_concentration(tidy, config):
    if config.signal_type == "concentration":
        factor = unit_factor(config.data_concentration_unit, config.report_unit)
        return tidy.assign(conc_raw=tidy["signal"] * factor)
    curve = config.standard_curve
    factor = unit_factor(curve.concentration_unit, config.report_unit)
    return tidy.assign(conc_raw=(tidy["signal"] - curve.intercept) / curve.slope * factor)


def detect_anomalies(tidy, params):
    rows = []
    for (run_id, well), group in tidy.groupby(["run_id", "well"], sort=False):
        window = group[group["t_rel_s"] <= params.window_s]
        row = {
            "run_id": run_id,
            "well": well,
            "n_window": len(window),
            "slope_per_s": np.nan,
            "r2": np.nan,
            "drop": np.nan,
        }
        if len(window) >= 3 and window["signal"].nunique() > 1:
            fit = stats.linregress(window["t_rel_s"], window["signal"])
            row.update(
                slope_per_s=fit.slope,
                r2=fit.rvalue**2,
                drop=-fit.slope * (window["t_rel_s"].max() - window["t_rel_s"].min()),
            )
        row["anomaly_flag"] = bool(
            row["slope_per_s"] < 0 and row["r2"] >= params.min_r2 and row["drop"] >= params.min_drop
        )
        rows.append(row)
    return pd.DataFrame(rows)


def _blank_series(usable, blank_group):
    blanks = usable[(usable["role"] == "blank") & (usable["blank_group"] == blank_group)]
    series = [(w["t_rel_s"].to_numpy(), w["conc_raw"].to_numpy()) for _, w in blanks.groupby(["run_id", "well"])]
    if not series:
        raise ValueError(
            f"all blank wells of blank_group={blank_group} are anomalous or missing; blank correction is impossible"
        )
    return series


def blank_correct(tidy):
    usable = tidy[~tidy["anomaly_flag"]]
    cache = {}
    pieces = []
    samples = tidy[tidy["role"] == "sample"]
    for _, well in samples.groupby(["run_id", "well"], sort=False):
        group = well["blank_group"].iloc[0]
        if group not in cache:
            cache[group] = _blank_series(usable, group)
        series = cache[group]
        t = well["t_rel_s"].to_numpy()
        stack = np.vstack([np.interp(t, bt, bc) for bt, bc in series])
        sd = stack.std(axis=0, ddof=1) if len(series) > 1 else np.full(len(t), np.nan)
        # np.interp 在范围外取端点值，记录以便追溯
        extrapolated = t > min(bt.max() for bt, _ in series) + 1e-6
        pieces.append(
            pd.DataFrame(
                {
                    "blank_mean": stack.mean(axis=0),
                    "blank_sd": sd,
                    "blank_n": len(series),
                    "blank_extrapolated": extrapolated,
                },
                index=well.index,
            )
        )
    tidy = tidy.join(pd.concat(pieces))
    tidy["conc_corrected"] = tidy["conc_raw"] - tidy["blank_mean"]
    # 负值只在 blank 校正之后归零，Method B 使用未归零的 conc_corrected
    tidy["conc_clipped"] = tidy["conc_corrected"].clip(lower=0)
    return tidy


def preprocess(readings, layout, config):
    tidy = build_tidy(readings, layout)
    anomalies = detect_anomalies(tidy, config.anomaly)
    tidy = tidy.merge(anomalies[["run_id", "well", "anomaly_flag"]], on=["run_id", "well"], how="left")
    tidy = to_concentration(tidy, config)
    return blank_correct(tidy), anomalies
