import numpy as np
import pandas as pd
from scipy import stats


def _active_samples(tidy):
    return tidy[(tidy["role"] == "sample") & (~tidy["anomaly_flag"])]


def method_a(tidy, params):
    k = params.n_edge_points
    rows = []
    for (run_id, well), group in _active_samples(tidy).groupby(["run_id", "well"], sort=False):
        window = group[group["t_rel_s"] <= params.window_s]
        row = {"run_id": run_id, "well": well, "n_window": len(window)}
        low, high = window["conc_clipped"].iloc[:k].mean(), window["conc_clipped"].iloc[-k:].mean()
        low_raw, high_raw = window["conc_corrected"].iloc[:k].mean(), window["conc_corrected"].iloc[-k:].mean()
        rows.append(
            {
                **row,
                "low_clipped": low,
                "high_clipped": high,
                "p_untruncated": high - low,
                "activity_A": max(high - low, 0.0),
                "p_noclip_untruncated": high_raw - low_raw,
                "activity_A_noclip": max(high_raw - low_raw, 0.0),
                "t_low_s": window["t_rel_s"].iloc[:k].mean(),
                "t_high_s": window["t_rel_s"].iloc[-k:].mean(),
                "status_A": "OK",
            }
        )
    return pd.DataFrame(rows)


def best_linear_window(t, y, min_points, min_r2):
    n = len(t)
    if n < min_points:
        return None
    t_mean, y_mean = t.mean(), y.mean()
    tc, yc = t - t_mean, y - y_mean

    def cumulative(a):
        return np.concatenate([[0.0], np.cumsum(a)])

    sx, sy, sxx, sxy, syy = (cumulative(a) for a in (tc, yc, tc * tc, tc * yc, yc * yc))
    i, j = np.triu_indices(n)
    keep = j - i + 1 >= min_points
    i, j = i[keep], j[keep]
    m = (j - i + 1).astype(float)
    wx, wy, wxx, wxy, wyy = (s[j + 1] - s[i] for s in (sx, sy, sxx, sxy, syy))
    var_x, var_y, cov = m * wxx - wx**2, m * wyy - wy**2, m * wxy - wx * wy
    with np.errstate(divide="ignore", invalid="ignore"):
        slope = cov / var_x
        r2 = cov**2 / (var_x * var_y)
    ok = (var_x > 0) & (var_y > 0) & (slope > 0) & (r2 >= min_r2)
    if not ok.any():
        return None
    candidates = np.flatnonzero(ok)
    best = candidates[np.lexsort((-r2[candidates], -m[candidates]))[0]]
    b = slope[best]
    a = (wy[best] - b * wx[best]) / m[best]
    return {
        "start": int(i[best]),
        "end": int(j[best]),
        "slope_per_s": b,
        "intercept": y_mean + a - b * t_mean,
        "r2": r2[best],
        "n_points": int(m[best]),
    }


def _trend_p_value(t, y):
    fit = stats.linregress(t, y)
    p_two_sided = 1.0 if np.isnan(fit.pvalue) else fit.pvalue
    p_one_sided = p_two_sided / 2 if fit.slope > 0 else 1 - p_two_sided / 2
    return fit.slope * 60, p_one_sided


def method_b(tidy, params):
    rows = []
    for (run_id, well), group in _active_samples(tidy).groupby(["run_id", "well"], sort=False):
        t, y = group["t_rel_s"].to_numpy(), group["conc_corrected"].to_numpy()
        fit = best_linear_window(t, y, params.min_points, params.min_r2)
        trend_slope, trend_p = _trend_p_value(t, y)
        row = {"run_id": run_id, "well": well, "trend_slope_per_min": trend_slope, "trend_p_one_sided": trend_p}
        if fit is not None:
            rows.append(
                {
                    **row,
                    "activity_B": fit["slope_per_s"] * 60,
                    "fit_intercept": fit["intercept"],
                    "fit_r2": fit["r2"],
                    "fit_n_points": fit["n_points"],
                    "fit_t_start_s": t[fit["start"]],
                    "fit_t_end_s": t[fit["end"]],
                    "status_B": "OK",
                }
            )
        elif trend_p >= params.activity_alpha:
            # ND 只表示整条曲线没有显著正向趋势，即未检出活性，按 0 计入均值
            rows.append({**row, "activity_B": 0.0, "status_B": "ND"})
        else:
            rows.append({**row, "status_B": "NC_no_linear_interval"})
    return pd.DataFrame(rows)
