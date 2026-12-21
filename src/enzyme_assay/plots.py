import math
import re
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from .config import display_unit  # noqa: E402
from .labels import column_title, format_condition, reference_tag  # noqa: E402

plt.rcParams.update(
    {
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "font.family": "sans-serif",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

HEATMAP_VMAX = 150.0


def slug(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")


def save_figure(fig, out_dir, name):
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"{name}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)


def _x_colors(values):
    values = sorted(values)
    cmap = plt.get_cmap("viridis")
    return {x: cmap(0.9 * i / max(len(values) - 1, 1)) for i, x in enumerate(values)}


def _grid(n_panels, ncols, width, height, **kwargs):
    ncols = min(ncols, n_panels)
    nrows = math.ceil(n_panels / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(width * ncols, height * nrows), squeeze=False, **kwargs)
    for ax in axes.flat[n_panels:]:
        ax.set_visible(False)
    return fig, axes.flat


def status_definitions(params):
    return {
        "ND": (
            f"ND = no activity detected: one-sided trend test over the whole curve gives "
            f"p ≥ {params.activity_alpha:g}. "
            "Activity is set to 0 and counted in the mean."
        ),
        "NC": (
            "NC = not computable (activity NOT ruled out): significant positive trend, but no interval with "
            f"≥ {params.min_points} points and R² ≥ {params.min_r2:g}. Not counted in the mean."
        ),
        "excluded": "excluded = removed by anomaly detection (decreasing signal); not used in any calculation.",
    }


def add_footnote(fig, lines):
    if lines:
        wrapped = [textwrap.fill(line, width=120) for line in lines]
        fig.text(0.01, -0.02, "\n".join(wrapped), fontsize=7, va="top")


def status_kinds(statuses):
    values = pd.Series(list(statuses)).astype(str)
    kinds = []
    if (values == "ND").any():
        kinds.append("ND")
    if values.str.startswith("NC").any():
        kinds.append("NC")
    if (values == "excluded_anomaly").any():
        kinds.append("excluded")
    return kinds


def plot_kinetics(tidy, config, out_dir):
    x_col, report_unit = config.residual.x_factor, config.report_unit
    samples = tidy[tidy["role"] == "sample"]
    labels = sorted(samples["group_label"].unique())
    colors = _x_colors(samples[x_col].unique())
    fig, axes = _grid(len(labels), 3, 4.2, 3.4)
    for ax, label in zip(axes, labels, strict=False):
        for (_, _), well in samples[samples["group_label"] == label].groupby(["run_id", "well"]):
            x = well[x_col].iloc[0]
            if well["anomaly_flag"].iloc[0]:
                ax.plot(well["t_rel_s"] / 60, well["conc_corrected"], "x--", color="0.6", ms=3, lw=0.8)
            else:
                ax.plot(well["t_rel_s"] / 60, well["conc_corrected"], "o-", color=colors[x], ms=2.5, lw=1)
        ax.axhline(0, color="0.55", ls="--", lw=0.8, zorder=0)
        ax.set_title(label, fontsize=9)
        ax.set_xlabel("Reader time (min)")
        ax.set_ylabel(f"Corrected concentration ({display_unit(report_unit)})")
    handles = [Line2D([], [], color=c, marker="o", label=f"{x:g}") for x, c in colors.items()]
    if samples["anomaly_flag"].any():
        handles.append(Line2D([], [], color="0.6", marker="x", ls="--", label="anomaly (excluded)"))
    fig.legend(handles=handles, title=column_title(x_col), loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False)
    fig.tight_layout()
    save_figure(fig, out_dir, "fig1_kinetics")


def _draw_fit_panel(ax, well, fit, config):
    ax.plot(well["t_rel_s"] / 60, well["conc_corrected"], "o-", color="0.2", ms=3, lw=1)
    params, status = config.method_b, str(fit["status_B"])
    if status == "OK":
        t = np.array([fit["fit_t_start_s"], fit["fit_t_end_s"]])
        ax.plot(t / 60, fit["fit_intercept"] + fit["activity_B"] / 60 * t, "--", color="tab:red", lw=1.6)
        rate = f"slope {fit['activity_B']:.3g} {display_unit(config.report_unit)}/min"
        text = f"{rate}\nR²={fit['fit_r2']:.3f}, n={int(fit['fit_n_points'])}"
    elif status == "ND":
        text = f"ND (no activity detected)\ntrend p={fit['trend_p_one_sided']:.2f} ≥ {params.activity_alpha:g}"
    elif status.startswith("NC"):
        criterion = f"no interval: R²≥{params.min_r2:g}, n≥{params.min_points}"
        text = f"NC (not computable)\n{criterion}\ntrend p={fit['trend_p_one_sided']:.1e}"
    else:
        text = "excluded (anomaly)"
    ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", fontsize=7)


def plot_fit_diagnostics(tidy, replicates, config, out_dir):
    x_col = config.residual.x_factor
    definitions = status_definitions(config.method_b)
    for label, group in replicates.groupby("group_label"):
        levels = sorted(group[x_col].unique())
        n_cols = int(group.groupby(x_col).size().max())
        fig, axes = plt.subplots(len(levels), n_cols, figsize=(3.2 * n_cols, 2.6 * len(levels)), squeeze=False)
        for ax in axes.flat:
            ax.set_visible(False)
        for r, x in enumerate(levels):
            for c, (_, fit) in enumerate(group[group[x_col] == x].sort_values("replicate").iterrows()):
                ax = axes[r][c]
                ax.set_visible(True)
                well = tidy[(tidy["run_id"] == fit["run_id"]) & (tidy["well"] == fit["well"])]
                _draw_fit_panel(ax, well, fit, config)
                ax.set_title(f"{format_condition(x_col, x)}, rep {fit['replicate']}", fontsize=8)
                ax.set_xlabel("Reader time (min)", fontsize=8)
        fig.suptitle(label, fontsize=10)
        fig.tight_layout()
        add_footnote(fig, [definitions[k] for k in status_kinds(group["status_B"])])
        save_figure(fig, out_dir, f"fig2_fit_{slug(label)}")


ACTIVITY_PLOTS = {
    "A": {"column": "activity_A", "ylabel": "Product released ({unit})", "prefix": "fig3_accumulated_product"},
    "B": {"column": "activity_B", "ylabel": "Catalytic rate ({unit}/min)", "prefix": "fig4_rate"},
}


def _mark_unvalued(ax, points, x_col, statuses, nd_mask):
    nd, nc = points[nd_mask], points[statuses.str.startswith("NC")]
    ax.scatter(nd[x_col], np.zeros(len(nd)), s=26, facecolors="none", edgecolors="0.35", zorder=4)
    ax.scatter(nc[x_col], np.zeros(len(nc)), s=30, marker="x", color="tab:red", zorder=4, clip_on=False)


def plot_activity_vs_x(replicates, summary, config, activity, out_dir):
    x_col, spec = config.residual.x_factor, ACTIVITY_PLOTS[activity]
    status_col = f"status_{activity}"
    definitions = status_definitions(config.method_b)
    stats = summary[summary["activity"] == activity]
    for enzyme, enzyme_stats in stats.groupby("enzyme"):
        labels = sorted(enzyme_stats["group_label"].unique())
        fig, axes = _grid(len(labels), 3, 3.8, 3.2, sharey=True)
        top = 0.0
        for ax, label in zip(axes, labels, strict=False):
            s = enzyme_stats[enzyme_stats["group_label"] == label].sort_values(x_col)
            points = replicates[replicates["group_label"] == label]
            ax.scatter(points[x_col], points[spec["column"]], s=12, color="0.6", zorder=2)
            statuses = points[status_col].astype(str)
            _mark_unvalued(ax, points, x_col, statuses, statuses == "ND")
            ax.errorbar(s[x_col], s["mean"], yerr=s["sd"], fmt="o-", color="tab:blue", capsize=3, zorder=3)
            ax.set_title(label, fontsize=9)
            ax.set_xlabel(column_title(x_col))
            ax.set_ylabel(spec["ylabel"].format(unit=display_unit(config.report_unit)))
            candidates = np.append((s["mean"] + s["sd"].fillna(0)).to_numpy(), points[spec["column"]].to_numpy())
            top = max(top, float(np.nanmax(candidates)))
        for ax in axes:
            ax.set_ylim(0, top * 1.1 if top > 0 else 1)
        fig.suptitle(enzyme, fontsize=11)
        fig.tight_layout()
        kinds = status_kinds(
            enzyme_status for enzyme_status in replicates.loc[replicates["enzyme"] == enzyme, status_col]
        )
        lines = [definitions[k] for k in kinds]
        if "ND" in kinds:
            lines.append("Hollow circle at 0 = ND replicate.")
        if "NC" in kinds:
            lines.append("Red × on the baseline = NC replicate (no value).")
        add_footnote(fig, lines)
        save_figure(fig, out_dir, f"{spec['prefix']}_{slug(str(enzyme))}")


def _cell_text_color(cmap, value):
    red, green, blue, _ = cmap(min(value, HEATMAP_VMAX) / HEATMAP_VMAX)
    return "white" if 0.299 * red + 0.587 * green + 0.114 * blue < 0.5 else "black"


def _heatmap_cell(ax, cmap, c, r, cell):
    if cell["status"] == "NC":
        ax.text(c, r, "NC", ha="center", va="center", fontsize=9, color="0.25")
        return
    color = _cell_text_color(cmap, cell["residual_pct"])
    if cell["status"] == "ND":
        ax.text(c, r - 0.08, "ND", ha="center", va="center", fontsize=10, color=color)
        ax.text(c, r + 0.25, "0%", ha="center", va="center", fontsize=6, color=color)
        return
    partial = "*" if cell["n_nd"] + cell["n_nc"] + cell["n_excluded"] > 0 else ""
    ax.text(c, r - 0.08, f"{cell['residual_pct']:.0f}%{partial}", ha="center", va="center", fontsize=10, color=color)
    sd = cell["residual_sd_pct"]
    sd_text = "" if np.isnan(sd) else f"±{sd:.0f}"
    ax.text(c, r + 0.25, sd_text, ha="center", va="center", fontsize=6, color=color)


def plot_residual_heatmap(residual, config, activity, out_dir):
    x_col = config.residual.x_factor
    unit = display_unit(config.report_unit)
    unit_label = unit if activity == "A" else f"{unit}/min"
    name = {"A": "fig5_residual_accumulated", "B": "fig6_residual_rate"}[activity]
    table = residual[residual["activity"] == activity]
    labels = sorted(table["group_label"].unique())
    levels = sorted(table[x_col].unique())
    fig = plt.figure(figsize=(1.3 * len(levels) + 2.6, 0.9 * len(labels) + 1.6))
    grid = fig.add_gridspec(1, 3, width_ratios=[1.1, len(levels), 0.12], wspace=0.06)
    ax_abs, ax_hm, ax_cb = (fig.add_subplot(grid[0, i]) for i in range(3))
    cmap = plt.get_cmap("YlGnBu").copy()
    cmap.set_bad("0.88")
    matrix = np.full((len(labels), len(levels)), np.nan)
    for r, label in enumerate(labels):
        row_table = table[table["group_label"] == label].set_index(x_col)
        for c, x in enumerate(levels):
            if x in row_table.index:
                cell = row_table.loc[x]
                matrix[r, c] = cell["residual_pct"]
                _heatmap_cell(ax_hm, cmap, c, r, cell)
    image = ax_hm.imshow(matrix, cmap=cmap, vmin=0, vmax=HEATMAP_VMAX, aspect="auto")
    ax_hm.set_xticks(range(len(levels)), [f"{x:g}" for x in levels])
    ax_hm.set_xlabel(column_title(x_col))
    ax_hm.set_yticks([])
    fig.colorbar(image, cax=ax_cb, label="Residual activity (%)")

    ax_abs.set_xlim(0, 1)
    ax_abs.set_ylim(len(labels) - 0.5, -0.5)
    ax_abs.set_xticks([])
    ax_abs.set_yticks(range(len(labels)), labels, fontsize=8)
    ax_abs.set_xlabel(f"Reference activity\n({unit_label})", fontsize=8)
    fallback_notes = []
    for r, label in enumerate(labels):
        first = table[table["group_label"] == label].iloc[0]
        if np.isnan(first["reference_mean"]):
            ax_abs.text(0.5, r, "NC", ha="center", va="center", fontsize=8)
            continue
        mark = "†" if first["reference_fallback"] else ""
        tag = reference_tag(x_col, first["reference_x"])
        ax_abs.text(0.5, r, f"{tag} = {first['reference_mean']:.3g}{mark}", ha="center", va="center", fontsize=9)
        if first["reference_fallback"]:
            fallback_notes.append(f"† {label}: 100% reference = {format_condition(x_col, first['reference_x'])}")
    for spine in ax_abs.spines.values():
        spine.set_visible(False)
    add_footnote(fig, _heatmap_notes(table, config, fallback_notes))
    save_figure(fig, out_dir, name)


def _heatmap_notes(table, config, fallback_notes):
    definitions = status_definitions(config.method_b)
    lines = []
    if (table["status"] == "ND").any():
        lines.append(definitions["ND"] + " Cell shows ND (residual 0%).")
    if table["status"].astype(str).str.startswith("NC").any():
        lines.append(definitions["NC"] + " Cell shows NC (grey); in the reference column NC = no usable reference.")
    if (table["n_nd"] + table["n_nc"] + table["n_excluded"] > 0)[table["status"] == "OK"].any():
        lines.append(
            "* = some replicates are ND (counted as 0), NC or excluded (not counted); counts in 05_summary.csv."
        )
    return lines + fallback_notes


def plot_all(tidy, replicates, summary, residual, config, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    plot_kinetics(tidy, config, out_dir)
    plot_fit_diagnostics(tidy, replicates, config, out_dir)
    for activity in ("A", "B"):
        plot_activity_vs_x(replicates, summary, config, activity, out_dir)
        plot_residual_heatmap(residual, config, activity, out_dir)
