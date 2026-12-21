import numpy as np
import pandas as pd

ACTIVITIES = {"A": "activity_A", "A_noclip": "activity_A_noclip", "B": "activity_B"}


STATUS_COLUMN = {"A": "status_A", "A_noclip": "status_A", "B": "status_B"}


def summarize(replicates, group_cols, x_col):
    frames = []
    for name, column in ACTIVITIES.items():
        status = replicates[STATUS_COLUMN[name]].astype(str)
        data = replicates.assign(
            _value=replicates[column],
            _nd=(status == "ND").astype(int),
            _nc=status.str.startswith("NC").astype(int),
            _excluded=(status == "excluded_anomaly").astype(int),
        )
        grouped = data.groupby([*group_cols, x_col], dropna=False)
        stats = grouped["_value"].agg(n="count", mean="mean", sd="std")
        counts = (
            grouped[["_nd", "_nc", "_excluded"]]
            .sum()
            .rename(columns={"_nd": "n_nd", "_nc": "n_nc", "_excluded": "n_excluded"})
        )
        frames.append(stats.join(counts).reset_index().assign(activity=name))
    return pd.concat(frames, ignore_index=True)


def _choose_reference(group, params):
    valid = group[group["mean"] > params.min_reference_activity].sort_values(params.x_factor)
    if valid.empty:
        return None
    exact = valid[valid[params.x_factor] == params.reference_value]
    return exact.iloc[0] if len(exact) else valid.iloc[0]


def _residual_group(group, params):
    ref = _choose_reference(group, params)
    out = group.copy()
    out["reference_x"] = np.nan if ref is None else ref[params.x_factor]
    out["reference_mean"] = np.nan if ref is None else ref["mean"]
    out["reference_fallback"] = False if ref is None else bool(ref[params.x_factor] != params.reference_value)
    if ref is None:
        out["residual_pct"] = np.nan
        out["residual_sd_pct"] = np.nan
        out["status"] = "NC_no_reference"
        return out
    scale = 100.0 / ref["mean"]
    out["residual_pct"] = out["mean"] * scale
    # 相对基准的两组重复相互独立，按一阶误差传播合并 SD；基准自身只含其自身的 SD
    ref_term = np.where(out[params.x_factor] == ref[params.x_factor], 0.0, out["mean"] * ref["sd"] / ref["mean"])
    out["residual_sd_pct"] = np.sqrt((out["sd"] * scale) ** 2 + (ref_term * scale) ** 2)
    no_activity = (out["mean"] == 0) & (out["n_nd"] == out["n"]) & (out["n"] > 0)
    out["status"] = np.where(out["mean"].isna(), "NC", np.where(no_activity, "ND", "OK"))
    return out


def residual_activity(summary, group_cols, params):
    pieces = []
    for _, group in summary.groupby([*group_cols, "activity"], dropna=False):
        pieces.append(_residual_group(group, params))
    return pd.concat(pieces, ignore_index=True)
