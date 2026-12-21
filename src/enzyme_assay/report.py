import base64
import datetime
import html

import pandas as pd

from .config import display_unit
from .legends import figure_legends
from .texts import HTML_LANG, LANGUAGE_NAMES, LANGUAGES, pair, tr

REPORT_FILES = {lang: f"report.{lang}.html" for lang in LANGUAGES}
FILE_DOCS = {
    "report": ("doc_report", []),
    "01_processed_readings.csv": (
        "doc_01",
        [
            ("run_id, well, time_s, signal", "doc_01_c1"),
            ("t_rel_s", "doc_01_c2"),
            ("role, sample_id, replicate, ...", "doc_01_c3"),
            ("anomaly_flag", "doc_01_c4"),
            ("conc_raw", "doc_01_c5"),
            ("blank_mean, blank_sd, blank_n", "doc_01_c6"),
            ("blank_extrapolated", "doc_01_c7"),
            ("conc_corrected", "doc_01_c8"),
            ("conc_clipped", "doc_01_c9"),
        ],
    ),
    "02_anomaly_report.csv": (
        "doc_02",
        [("n_window", "doc_02_c1"), ("slope_per_s, r2, drop", "doc_02_c2"), ("anomaly_flag", "doc_02_c3")],
    ),
    "03_warnings.csv": (
        "doc_03",
        [("category", "doc_03_c1"), ("subject", "doc_03_c2"), ("message_zh, message_en, message_ja", "doc_03_c3")],
    ),
    "04_replicate_activity.csv": (
        "doc_04",
        [
            ("activity_A", "doc_04_c1"),
            ("p_untruncated", "doc_04_c2"),
            ("activity_A_noclip", "doc_04_c3"),
            ("low_clipped, high_clipped", "doc_04_c4"),
            ("activity_B", "doc_04_c5"),
            ("fit_intercept, fit_r2, fit_n_points", "doc_04_c6"),
            ("trend_slope_per_min, trend_p_one_sided", "doc_04_c7"),
            ("fit_t_start_s, fit_t_end_s", "doc_04_c8"),
            ("status_A", "doc_04_c9"),
            ("status_B", "doc_04_c10"),
        ],
    ),
    "05_summary.csv": (
        "doc_05",
        [("n", "doc_05_c1"), ("n_nd, n_nc, n_excluded", "doc_05_c2"), ("mean, sd", "doc_05_c3")],
    ),
    "06_residual_activity.csv": (
        "doc_06",
        [
            ("residual_pct, residual_sd_pct", "doc_06_c1"),
            ("reference_x, reference_mean", "doc_06_c2"),
            ("reference_fallback", "doc_06_c3"),
            ("status", "doc_06_c4"),
        ],
    ),
    "run_info.json": ("doc_run_info", []),
}
FIGURE_DOCS = {
    "fig1_kinetics": "doc_fig1",
    "fig2_fit_": "doc_fig2",
    "fig3_accumulated_product_": "doc_fig3",
    "fig4_rate_": "doc_fig4",
    "fig5_residual_accumulated": "doc_fig5",
    "fig6_residual_rate": "doc_fig6",
}
CSS = """
body{font-family:-apple-system,'PingFang SC','Hiragino Sans','Microsoft YaHei','Yu Gothic',sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;color:#222;line-height:1.6}
h1{border-bottom:2px solid #333;padding-bottom:.3em} h2{margin-top:2em;border-bottom:1px solid #ccc;padding-bottom:.2em}
table.tbl{border-collapse:collapse;font-size:.85em;margin:.6em 0} .tbl th,.tbl td{border:1px solid #ccc;padding:3px 8px;text-align:left}
.tbl th{background:#f0f0f0} code,pre{background:#f6f6f6;font-size:.9em} pre{padding:.8em;overflow-x:auto}
.formula{background:#f8f8fc;border-left:3px solid #66a;padding:.4em .8em;margin:.5em 0;font-family:'STIX Two Math','Cambria Math',serif}
img{max-width:100%} .meta{color:#555;font-size:.9em} figure{margin:1.2em 0} figcaption{font-size:.88em;color:#333;background:#f7f7f7;border-left:3px solid #999;padding:.5em .8em;margin-top:.3em} details{margin:.5em 0} summary{cursor:pointer}
.warn{background:#fff6e0} .ok{color:#287a28}
"""


def _table(frame, lang, float_digits=4):
    if frame.empty:
        return f"<p class='ok'>{tr(lang, 'none')}</p>"
    return frame.to_html(
        index=False, border=0, classes="tbl", na_rep="", float_format=lambda v: f"{v:.{float_digits}g}"
    )


def _esc(value):
    return html.escape(str(value))


def _image(path):
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"<img src='data:image/png;base64,{data}' alt='{_esc(path.stem)}'>"


def _method_section(lang, config):
    unit = display_unit(config.report_unit)
    a, b, an, rs = config.method_a, config.method_b, config.anomaly, config.residual
    if config.signal_type == "concentration":
        curve = tr(lang, "m_curve_conc", data_unit=display_unit(config.data_concentration_unit), unit=unit)
    else:
        c = config.standard_curve
        curve = tr(
            lang,
            "m_curve_std",
            intercept=c.intercept,
            slope=c.slope,
            signal_unit=config.signal_unit,
            c_unit=display_unit(c.concentration_unit),
            slope_unit=c.slope_unit,
            unit=unit,
        )
    k = a.n_edge_points
    return (
        f"<h3>{tr(lang, 'm_1')}</h3><p>{curve}</p>"
        f"<h3>{tr(lang, 'm_2')}</h3>{tr(lang, 'm_2_body', window=an.window_s, r2=an.min_r2, drop=an.min_drop)}"
        f"<h3>{tr(lang, 'm_3')}</h3>{tr(lang, 'm_3_body')}"
        f"<h3>{tr(lang, 'm_4')}</h3>{tr(lang, 'm_4_body', window=a.window_s, k=k, two_k=2 * k)}"
        f"<h3>{tr(lang, 'm_5')}</h3>"
        f"{tr(lang, 'm_5_body', points=b.min_points, r2=b.min_r2, alpha=b.activity_alpha, unit=unit)}"
        f"<h3>{tr(lang, 'm_6')}</h3>"
        f"{tr(lang, 'm_6_body', x=_esc(rs.x_factor), ref=rs.reference_value, min_ref=rs.min_reference_activity)}"
    )


def _design_section(lang, results):
    replicates = results["replicates"]
    flagged = int(results["anomalies"]["anomaly_flag"].sum())
    summary = tr(
        lang,
        "design_summary",
        runs=replicates["run_id"].nunique(),
        wells=len(results["anomalies"]),
        samples=len(replicates),
        groups=replicates["group_label"].nunique(),
        flagged=flagged,
    )
    table = (
        replicates.groupby("group_label")
        .agg(wells=("well", "count"), runs=("run_id", "nunique"))
        .reset_index()
        .rename(
            columns={"group_label": tr(lang, "col_group"), "wells": tr(lang, "col_wells"), "runs": tr(lang, "col_runs")}
        )
    )
    return f"<p>{summary}</p>{_table(table, lang)}"


def _anomaly_section(lang, results, x_col):
    anomalies = results["anomaly_report"]
    flagged = anomalies[anomalies["anomaly_flag"]]
    cols = ["run_id", "well", "role", "sample_id", "n_window", "slope_per_s", "r2", "drop"]
    replicates = results["replicates"]
    missing = replicates[replicates["status_A"].ne("OK") | replicates["status_B"].ne("OK")]
    missing = missing[["run_id", "well", "group_label", x_col, "status_A", "status_B"]]
    warnings = results["warnings"][["category", "subject", f"message_{lang}"]].rename(
        columns={f"message_{lang}": "message"}
    )
    return (
        f"<h3>{tr(lang, 'a_flagged')}</h3>{_table(flagged[cols], lang)}"
        f"<h3>{tr(lang, 'a_warnings')}</h3><p>{tr(lang, 'a_warnings_note')}</p>{_table(warnings, lang)}"
        f"<h3>{tr(lang, 'a_status')}</h3><p>{tr(lang, 'a_status_note')}</p>{_table(missing, lang)}"
    )


def _residual_cell(lang, cell):
    if cell["status"] == "NC":
        return "NC"
    if cell["status"] == "ND":
        return tr(lang, "r_nd_cell")
    sd = "" if pd.isna(cell["residual_sd_pct"]) else f" ± {cell['residual_sd_pct']:.0f}"
    mark = " †" if cell["reference_fallback"] else ""
    partial = " *" if cell["n_nd"] + cell["n_nc"] + cell["n_excluded"] > 0 else ""
    return f"{cell['residual_pct']:.0f}{sd}{mark}{partial}"


def _residual_tables(lang, results, x_col):
    residual = results["residual"]
    parts = []
    for activity in ("A", "B"):
        table = residual[residual["activity"] == activity]
        levels = sorted(table[x_col].unique())
        rows = []
        for label, group in table.groupby("group_label"):
            row = {tr(lang, "col_group"): label}
            for x in levels:
                cell = group[group[x_col] == x]
                row[f"{x:g}"] = _residual_cell(lang, cell.iloc[0]) if len(cell) else ""
            rows.append(row)
        title = tr(lang, "r_title", name=tr(lang, f"r_name_{activity}"))
        parts.append(f"<h3>{title}</h3>{_table(pd.DataFrame(rows), lang)}")
    return "".join(parts) + f"<p class='meta'>{tr(lang, 'r_note')}</p>"


def _figure_block(path, legends):
    return f"<figure>{_image(path)}<figcaption>{legends.get(path.stem, '')}</figcaption></figure>"


def _figures_section(lang, out_dir, legends):
    figure_dir = out_dir / "figures"
    if not figure_dir.exists():
        return f"<p>{tr(lang, 'f_none')}</p>"
    pngs = sorted(figure_dir.glob("*.png"))
    main = [p for p in pngs if not p.name.startswith("fig2_")]
    fits = [p for p in pngs if p.name.startswith("fig2_")]
    body = "".join(_figure_block(p, legends) for p in main)
    if fits:
        body += (
            f"<details><summary>{tr(lang, 'f_fit_details')}</summary>"
            + "".join(_figure_block(p, legends) for p in fits)
            + "</details>"
        )
    return body


def _count_rows(path):
    return len(pd.read_csv(path)), len(pd.read_csv(path, nrows=0).columns)


def _file_section(lang, out_dir):
    items = []
    for name, (doc_key, columns) in FILE_DOCS.items():
        path = out_dir / name
        if name != "report" and not path.exists():
            continue
        shown = (
            "<br>".join(f"<code>{f}</code>" for f in REPORT_FILES.values())
            if name == "report"
            else f"<code>{name}</code>"
        )
        shape = ""
        if name.endswith(".csv"):
            rows, cols = _count_rows(path)
            shape = tr(lang, "file_shape", rows=rows, cols=cols)
        detail = ""
        if columns:
            table = pd.DataFrame([(c, tr(lang, k)) for c, k in columns], columns=pair(lang, "file_col_header"))
            detail = f"<details><summary>{tr(lang, 'file_main_cols')}</summary>{_table(table, lang)}</details>"
        items.append(f"<tr><td>{shown}</td><td>{tr(lang, doc_key)}{detail}</td><td>{shape}</td></tr>")
    figure_dir = out_dir / "figures"
    if figure_dir.exists():
        names = sorted(p.stem for p in figure_dir.glob("*.png"))
        for prefix, doc_key in FIGURE_DOCS.items():
            matched = [n for n in names if n.startswith(prefix)]
            if matched:
                files = "<br>".join(f"<code>figures/{n}.png / .svg</code>" for n in matched)
                items.append(
                    f"<tr><td>{files}</td><td>{tr(lang, doc_key)}</td><td>{tr(lang, 'file_figure_size')}</td></tr>"
                )
    header = "".join(f"<th>{h}</th>" for h in pair(lang, "file_cols"))
    return f"<table class='tbl'><tr>{header}</tr>" + "".join(items) + "</table>"


def _repro_section(lang, run_info):
    columns = pair(lang, "repro_cols")
    inputs = pd.DataFrame(
        [dict(zip(columns, (k, v["path"], v["sha256"]), strict=True)) for k, v in run_info["inputs"].items()]
    )
    versions = tr(lang, "repro_versions", versions=_esc(", ".join(f"{k} {v}" for k, v in run_info["versions"].items())))
    return f"{_table(inputs, lang)}<p>{versions}</p><details><summary>experiment.yaml</summary><pre>{_esc(run_info['config'])}</pre></details>"


def _language_nav(current):
    links = [
        f"<b>{LANGUAGE_NAMES[lang]}</b>"
        if lang == current
        else f"<a href='{REPORT_FILES[lang]}'>{LANGUAGE_NAMES[lang]}</a>"
        for lang in LANGUAGES
    ]
    return "<p class='meta'>" + " | ".join(links) + "</p>"


def _render(lang, out_dir, config, run_info, results, stamp):
    x_col = config.residual.x_factor
    title = tr(lang, "title")
    meta = tr(
        lang, "meta", stamp=stamp, signal_type=_esc(config.signal_type), unit=_esc(display_unit(config.report_unit))
    )
    legends = figure_legends(lang, out_dir, config, results)
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>
{_language_nav(lang)}
<h1>{title}</h1>
<p class="meta">{meta}</p>
<h2>{tr(lang, "h_design")}</h2>{_design_section(lang, results)}
<h2>{tr(lang, "h_methods")}</h2>{_method_section(lang, config)}
<h2>{tr(lang, "h_anomaly")}</h2>{_anomaly_section(lang, results, x_col)}
<h2>{tr(lang, "h_results")}</h2>{_residual_tables(lang, results, x_col)}
<h2>{tr(lang, "h_figures")}</h2>{_figures_section(lang, out_dir, legends)}
<h2>{tr(lang, "h_files")}</h2>{_file_section(lang, out_dir)}
<h2>{tr(lang, "h_repro")}</h2>{_repro_section(lang, run_info)}
</body></html>"""


def write_report(out_dir, config, run_info, results):
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for lang in LANGUAGES:
        text = _render(lang, out_dir, config, run_info, results, stamp)
        (out_dir / REPORT_FILES[lang]).write_text(text, encoding="utf-8")
