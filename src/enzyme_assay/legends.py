import html

from .config import display_unit
from .plots import slug
from .texts import tr

HEATMAP_RANGE = "0–150%"


def _esc(value):
    return html.escape(str(value))


def _status_counts(status):
    status = status.astype(str)
    return {
        "OK": int((status == "OK").sum()),
        "ND": int((status == "ND").sum()),
        "NC": int(status.str.startswith("NC").sum()),
        "excluded": int((status == "excluded_anomaly").sum()),
    }


def _definitions(lang, config, counts):
    params = config.method_b
    texts = []
    if counts["ND"]:
        texts.append(tr(lang, "l_def_nd", alpha=params.activity_alpha))
    if counts["NC"]:
        texts.append(tr(lang, "l_def_nc", points=params.min_points, r2=params.min_r2))
    if counts["excluded"]:
        texts.append(tr(lang, "l_def_excl"))
    return " ".join(texts)


def _kinetics(lang, config, results):
    wells = results["replicates"]
    x_col = config.residual.x_factor
    levels = tr(lang, "l_list").join(f"{x:g}" for x in sorted(wells[x_col].unique()))
    return tr(
        lang,
        "l_fig1",
        unit=display_unit(config.report_unit),
        wells=len(wells),
        groups=wells["group_label"].nunique(),
        x=_esc(x_col),
        levels=levels,
        excluded=int(wells["anomaly_flag"].sum()),
    )


def _fit(lang, config, results, label):
    group = results["replicates"][results["replicates"]["group_label"] == label]
    counts = _status_counts(group["status_B"])
    params = config.method_b
    text = tr(
        lang,
        "l_fig2",
        label=_esc(label),
        x=_esc(config.residual.x_factor),
        points=params.min_points,
        r2=params.min_r2,
        n=len(group),
        ok=counts["OK"],
        nd=counts["ND"],
        nc=counts["NC"],
        excl=counts["excluded"],
    )
    return text + " " + _definitions(lang, config, counts)


def _activity(lang, config, results, enzyme, activity):
    x_col, unit = config.residual.x_factor, display_unit(config.report_unit)
    summary = results["summary"]
    stats = summary[(summary["activity"] == activity) & (summary["enzyme"] == enzyme)]
    replicates = results["replicates"]
    replicates = replicates[replicates["enzyme"] == enzyme]
    counts = _status_counts(replicates[f"status_{activity}"])
    common = tr(
        lang,
        "l_common",
        groups=stats["group_label"].nunique(),
        n_min=int(stats["n"].min()),
        n_max=int(stats["n"].max()),
    )
    if activity == "A":
        a = config.method_a
        return tr(
            lang,
            "l_fig3",
            enzyme=_esc(enzyme),
            x=_esc(x_col),
            window=a.window_s,
            unit=unit,
            k=a.n_edge_points,
            common=common,
            excluded=counts["excluded"],
        )
    marks = []
    if counts["ND"]:
        marks.append(tr(lang, "l_mark_nd", n=counts["ND"]))
    if counts["NC"]:
        marks.append(tr(lang, "l_mark_nc", n=counts["NC"]))
    mark_text = tr(lang, "l_semicolon").join(marks) + tr(lang, "l_end") if marks else ""
    return tr(
        lang,
        "l_fig4",
        enzyme=_esc(enzyme),
        x=_esc(x_col),
        unit=unit,
        common=common,
        marks=mark_text,
        defs=_definitions(lang, config, counts),
    )


def _heatmap(lang, config, results, activity):
    residual = results["residual"]
    table = residual[residual["activity"] == activity]
    x_col, rs = config.residual.x_factor, config.residual
    unit = display_unit(config.report_unit)
    status = table["status"].astype(str)
    counts = {
        "ND": int((status == "ND").sum()),
        "NC": int(status.str.startswith("NC").sum()),
        "partial": int(((table["n_nd"] + table["n_nc"] + table["n_excluded"] > 0) & (status == "OK")).sum()),
    }
    fallback = table[table["reference_fallback"]].drop_duplicates("group_label")
    parts = [
        tr(
            lang,
            "l_heat",
            number={"A": "5", "B": "6"}[activity],
            name=tr(lang, f"l_heat_name_{activity}"),
            x=_esc(x_col),
            range=HEATMAP_RANGE,
            ref=rs.reference_value,
            unit_label=unit if activity == "A" else f"{unit}/min",
        )
    ]
    if len(fallback):
        names = tr(lang, "l_semicolon").join(
            tr(lang, "l_heat_fallback_item", label=_esc(r["group_label"]), x=r["reference_x"])
            for _, r in fallback.iterrows()
        )
        parts.append(tr(lang, "l_heat_fallback", min_ref=rs.min_reference_activity, names=names))
    if counts["ND"]:
        parts.append(tr(lang, "l_heat_nd", n=counts["ND"]))
    if counts["NC"]:
        parts.append(tr(lang, "l_heat_nc", n=counts["NC"]))
    if counts["partial"]:
        parts.append(tr(lang, "l_heat_partial", n=counts["partial"]))
    return " ".join(parts)


def figure_legends(lang, out_dir, config, results):
    figure_dir = out_dir / "figures"
    if not figure_dir.exists():
        return {}
    labels = {slug(label): label for label in results["replicates"]["group_label"].unique()}
    enzymes = {slug(str(e)): e for e in results["replicates"]["enzyme"].unique()}
    legends = {"fig1_kinetics": _kinetics(lang, config, results)}
    for stem in sorted(p.stem for p in figure_dir.glob("*.png")):
        if stem.startswith("fig2_fit_"):
            legends[stem] = _fit(lang, config, results, labels[stem.removeprefix("fig2_fit_")])
        elif stem.startswith("fig3_accumulated_product_"):
            legends[stem] = _activity(
                lang, config, results, enzymes[stem.removeprefix("fig3_accumulated_product_")], "A"
            )
        elif stem.startswith("fig4_rate_"):
            legends[stem] = _activity(lang, config, results, enzymes[stem.removeprefix("fig4_rate_")], "B")
    legends["fig5_residual_accumulated"] = _heatmap(lang, config, results, "A")
    legends["fig6_residual_rate"] = _heatmap(lang, config, results, "B")
    return legends
