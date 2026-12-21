import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from enzyme_assay.cli import main
from enzyme_assay.config import load_config, write_config
from enzyme_assay.pipeline import run_analysis

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "synthetic_assay"
BLANK_SIGNAL = 0.045
SLOPE = 3.319
CONFIG = """
signal_type: absorbance
signal_unit: A
standard_curve: {intercept: 0.060, slope: 3.319, slope_unit: A/mM, concentration_unit: mM}
report_unit: uM
"""
LAYOUT_COLUMNS = [
    "run_id", "well", "role", "sample_id", "replicate", "enzyme", "enzyme_conc", "enzyme_conc_unit",
    "preinc_time_h", "preinc_temp_C", "preinc_pH", "reaction_temp_C", "reaction_pH", "blank_group",
]  # fmt: skip


def write_dataset(directory, rates_by_hours, sample_overrides=None, n_reps=3, seed=0):
    rng = np.random.default_rng(seed)
    times = np.arange(0, 301, 20.0)
    readings, layout = [], []
    for hours, rate in rates_by_hours.items():
        run_id = f"pre{hours:g}h"
        wells = [("blank", rep, 0.0) for rep in range(1, n_reps + 1)]
        wells += [("sample", rep, rate) for rep in range(1, n_reps + 1)]
        for role, rep, true_rate in wells:
            well = f"{role}-{rep}"
            signal = BLANK_SIGNAL + SLOPE * true_rate * times / 60 / 1000
            if sample_overrides and (hours, well) in sample_overrides:
                signal = sample_overrides[(hours, well)](times)
            signal = signal + rng.normal(0, 0.0004, len(times))
            readings += [
                {"run_id": run_id, "well": well, "time_s": t, "signal": s} for t, s in zip(times, signal, strict=True)
            ]
            layout.append(
                {
                    "run_id": run_id, "well": well, "role": role, "sample_id": role, "replicate": rep,
                    "enzyme": "E1" if role == "sample" else None,
                    "enzyme_conc": 10.0 if role == "sample" else None,
                    "enzyme_conc_unit": "nM" if role == "sample" else None,
                    "preinc_time_h": hours, "preinc_temp_C": 30, "preinc_pH": None,
                    "reaction_temp_C": 30, "reaction_pH": None, "blank_group": f"blank_{hours:g}h",
                }
            )  # fmt: skip
    pd.DataFrame(readings).to_csv(directory / "readings.csv", index=False)
    pd.DataFrame(layout)[LAYOUT_COLUMNS].to_csv(directory / "layout.csv", index=False)
    (directory / "experiment.yaml").write_text(CONFIG, encoding="utf-8")
    return directory


def analyze(directory, layout_name="layout.csv", make_figures=False):
    return run_analysis(
        directory / "readings.csv",
        directory / layout_name,
        directory / "experiment.yaml",
        directory / "out",
        make_figures,
    )


def residual_row(result, activity, hours):
    table = result["residual"]
    return table[(table["activity"] == activity) & (table["preinc_time_h"] == hours)].iloc[0]


def test_recovers_known_rate_and_residual(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    result = analyze(tmp_path)
    assert residual_row(result, "B", 0.0)["mean"] == pytest.approx(2.0, rel=0.03)
    assert residual_row(result, "B", 1.0)["residual_pct"] == pytest.approx(50, abs=3)
    expected_a = 2.0 * 140 / 60
    assert residual_row(result, "A", 0.0)["mean"] == pytest.approx(expected_a, rel=0.08)
    assert residual_row(result, "A", 0.0)["residual_sd_pct"] > 0
    assert not result["anomalies"]["anomaly_flag"].any()


def test_anomalous_well_is_reported_and_excluded(tmp_path):
    decreasing = {(0, "sample-2"): lambda t: 0.060 - 0.0001 * t / 6}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=decreasing)
    result = analyze(tmp_path)
    flagged = result["anomalies"].query("anomaly_flag")
    assert list(flagged["well"]) == ["sample-2"] and list(flagged["run_id"]) == ["pre0h"]
    row = residual_row(result, "B", 0.0)
    assert row["n"] == 2
    replicates = result["replicates"]
    assert (replicates.query("well == 'sample-2' and run_id == 'pre0h'")["status_B"] == "excluded_anomaly").all()


def test_zero_reference_falls_back_to_next_level(tmp_path):
    write_dataset(tmp_path, {0: 0.0, 0.5: 2.0, 1: 1.0})
    result = analyze(tmp_path)
    row = residual_row(result, "B", 1.0)
    assert row["reference_x"] == 0.5 and bool(row["reference_fallback"])
    assert row["residual_pct"] == pytest.approx(50, abs=4)
    assert residual_row(result, "B", 0.5)["residual_pct"] == pytest.approx(100)


def test_negative_corrected_values_are_clipped_before_method_a(tmp_path):
    write_dataset(tmp_path, {0: 0.0, 1: 2.0})
    tidy = analyze(tmp_path)["tidy"]
    samples = tidy[tidy["role"] == "sample"]
    assert (samples["conc_clipped"] >= 0).all()
    assert (samples["conc_corrected"] < 0).any()


def test_xlsx_layout_and_cli_figures(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    pd.read_csv(tmp_path / "layout.csv").to_excel(tmp_path / "layout.xlsx", index=False)
    result = analyze(tmp_path, layout_name="layout.xlsx")
    assert residual_row(result, "B", 1.0)["residual_pct"] == pytest.approx(50, abs=3)
    main(
        [
            "run", "--readings", str(tmp_path / "readings.csv"), "--layout", str(tmp_path / "layout.xlsx"),
            "--config", str(tmp_path / "experiment.yaml"), "--out", str(tmp_path / "cli_out"),
        ]
    )  # fmt: skip
    figures = {p.name for p in (tmp_path / "cli_out" / "figures").iterdir()}
    for prefix in (
        "fig1_kinetics",
        "fig3_accumulated_product_E1",
        "fig4_rate_E1",
        "fig5_residual_accumulated",
        "fig6_residual_rate",
    ):
        assert f"{prefix}.png" in figures and f"{prefix}.svg" in figures
    assert any(name.startswith("fig2_fit_") for name in figures)


def test_validation_reports_missing_blank_group(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    layout = pd.read_csv(tmp_path / "layout.csv")
    layout.loc[layout["role"] == "blank", "blank_group"] = "other"
    layout.to_csv(tmp_path / "layout.csv", index=False)
    with pytest.raises(ValueError, match="没有 blank 孔"):
        analyze(tmp_path)


def test_synthetic_example_flags_only_the_planted_blank_anomaly(tmp_path):
    result = run_analysis(
        EXAMPLE / "readings.csv",
        EXAMPLE / "layout.csv",
        EXAMPLE / "experiment.yaml",
        tmp_path / "out",
        make_figures=True,
    )
    flagged = result["anomalies"].query("anomaly_flag")
    assert list(zip(flagged["run_id"], flagged["well"], strict=True)) == [("pre1h", "blank40-2")]
    reference = result["residual"].query("preinc_time_h == 0 and status == 'OK'")
    assert reference["residual_pct"].to_numpy() == pytest.approx(100)
    assert residual_row(result, "B", 0.0)["mean"] > 0


def test_blank_condition_mismatch_is_a_warning_not_an_error(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    layout = pd.read_csv(tmp_path / "layout.csv")
    layout.loc[(layout["role"] == "blank") & (layout["run_id"] == "pre1h"), "preinc_temp_C"] = 40
    layout.to_csv(tmp_path / "layout.csv", index=False)
    result = analyze(tmp_path)
    warnings = result["warnings"]
    assert list(warnings.query("category == 'blank_condition_mismatch'")["subject"]) == ["blank_1h"]
    saved = pd.read_csv(tmp_path / "out" / "03_warnings.csv")
    assert "blank_condition_mismatch" in set(saved["category"])


def test_report_html_documents_methods_anomalies_and_files(tmp_path):
    decreasing = {(0, "sample-2"): lambda t: 0.060 - 0.0001 * t / 6}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=decreasing)
    analyze(tmp_path, make_figures=True)
    text = (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    for expected in (
        "数据处理方法",
        "异常报告",
        "输出文件清单",
        "01_processed_readings.csv",
        "06_residual_activity.csv",
    ):
        assert expected in text
    assert "sample-2" in text and "data:image/png;base64" in text
    assert "≥ 0.7" in text


def test_report_is_written_in_three_languages(tmp_path):
    step = {(1, f"sample-{i}"): (lambda t: 0.045 + 0.02 * (t > 150)) for i in (1, 2, 3)}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=step)
    analyze(tmp_path, make_figures=True)
    out = tmp_path / "out"
    texts = {lang: (out / f"report.{lang}.html").read_text(encoding="utf-8") for lang in ("zh", "en", "ja")}
    assert (
        '<html lang="zh-CN">' in texts["zh"] and '<html lang="en">' in texts["en"] and '<html lang="ja">' in texts["ja"]
    )
    assert "Anomaly report" in texts["en"] and "異常レポート" in texts["ja"] and "异常报告" in texts["zh"]
    assert "<b>Figure 5. Heat map of residual activity" in texts["en"]
    assert "残存活性ヒートマップ" in texts["ja"]
    english = re.sub(r"<pre>.*?</pre>|中文|日本語", "", texts["en"], flags=re.S)
    assert not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", english)
    assert re.search(r"[\u3040-\u30ff]", texts["ja"]) and not re.search(r"[\u3040-\u30ff]", texts["zh"])
    figures = len(list((out / "figures").glob("*.png")))
    for text in texts.values():
        assert text.count("<figcaption>") == figures and "<figcaption></figcaption>" not in text
        assert "report.zh.html" in text and "report.en.html" in text and "report.ja.html" in text
    saved = pd.read_csv(out / "03_warnings.csv")
    assert {"message_zh", "message_en", "message_ja"} <= set(saved.columns)
    assert saved["message_en"].notna().all() and saved["message_ja"].notna().all()


def test_every_text_has_three_nonempty_translations():
    from enzyme_assay.texts import LANGUAGES, TEXTS

    for key, values in TEXTS.items():
        assert len(values) == len(LANGUAGES) and all(v.strip() for v in values), key


def test_report_is_written_without_figures(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    analyze(tmp_path, make_figures=False)
    assert "--no-figures" in (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    assert "--no-figures" in (tmp_path / "out" / "report.en.html").read_text(encoding="utf-8")


def test_infeasible_method_a_window_stops_before_running(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    (tmp_path / "experiment.yaml").write_text(CONFIG + "method_a: {window_s: 60}\n", encoding="utf-8")
    with pytest.raises(ValueError) as error:
        analyze(tmp_path)
    message = str(error.value)
    assert "method_a.window_s=60 s" in message and "至少需要 6 个读数点" in message
    assert "增大到至少 100 s" in message and "pre0h/sample-1" in message
    assert not (tmp_path / "out" / "04_replicate_activity.csv").exists()


def test_infeasible_anomaly_window_and_method_b_points_are_reported_together(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    config = CONFIG + "anomaly: {window_s: 20}\nmethod_b: {min_points: 40}\n"
    (tmp_path / "experiment.yaml").write_text(config, encoding="utf-8")
    with pytest.raises(ValueError) as error:
        analyze(tmp_path)
    message = str(error.value)
    assert "anomaly.window_s=20 s" in message and "method_b.min_points=40" in message
    assert "不超过 16" in message


def test_flat_sample_is_nd_with_zero_activity_and_counted_in_mean(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 0.0})
    result = analyze(tmp_path, make_figures=True)
    wells = result["replicates"].query("run_id == 'pre1h'")
    assert (wells["status_B"] == "ND").all() and (wells["activity_B"] == 0).all()
    row = residual_row(result, "B", 1.0)
    assert row["n"] == 3 and row["n_nd"] == 3 and row["mean"] == 0
    assert row["status"] == "ND" and row["residual_pct"] == 0
    assert not result["warnings"]["category"].str.contains("Method_B_NC").any()
    svg = (tmp_path / "out" / "figures" / "fig6_residual_rate.svg").read_text(encoding="utf-8")
    assert "ND = no activity detected" in svg


def test_active_but_nonlinear_sample_is_nc_not_nd(tmp_path):
    step = {(1, f"sample-{i}"): (lambda t: 0.045 + 0.02 * (t > 150)) for i in (1, 2, 3)}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=step)
    result = analyze(tmp_path, make_figures=True)
    wells = result["replicates"].query("run_id == 'pre1h'")
    assert (wells["status_B"] == "NC_no_linear_interval").all() and wells["activity_B"].isna().all()
    row = residual_row(result, "B", 1.0)
    assert row["status"] == "NC" and pd.isna(row["residual_pct"]) and row["n"] == 0
    assert "Method_B_NC" in set(result["warnings"]["category"])
    figures = tmp_path / "out" / "figures"
    heatmap = (figures / "fig6_residual_rate.svg").read_text(encoding="utf-8")
    assert "NC = not computable" in heatmap and "ND = no activity detected" not in heatmap
    fit = next(figures.glob("fig2_fit_*.svg")).read_text(encoding="utf-8")
    assert "NC = not computable" in fit
    assert "Method_B_NC" in (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")


def test_every_figure_in_report_has_a_script_generated_legend(tmp_path):
    step = {(1, f"sample-{i}"): (lambda t: 0.045 + 0.02 * (t > 150)) for i in (1, 2, 3)}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=step)
    analyze(tmp_path, make_figures=True)
    text = (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    figures = len(list((tmp_path / "out" / "figures").glob("*.png")))
    assert text.count("<figcaption>") == figures and "<figcaption></figcaption>" not in text
    for expected in (
        "Figure 1　反应动力学曲线",
        "Figure 2　拟合区间诊断",
        "Figure 3　累计产物释放量",
        "Figure 4　催化速率",
    ):
        assert expected in text
    assert "Figure 5　累计产物释放量的残余活性热图" in text and "Figure 6　催化速率的残余活性热图" in text
    assert "<b>NC</b>（无法计算）" in text and "不表示没有活性" in text
    assert "误差棒为样本标准差" in text and "窗口 0–180 s" in text


def test_legend_reports_nd_only_when_present(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 0.0})
    analyze(tmp_path, make_figures=True)
    text = (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    assert "<b>ND</b>（未检出活性）" in text and "空心圆（位于 0）" in text
    assert "红色 ×" not in text


def test_default_template_requires_standard_curve_and_matches_defaults(tmp_path):
    template = ROOT / "templates" / "experiment.yaml"
    with pytest.raises(ValueError, match="standard_curve 未填写"):
        load_config(template)
    filled = (
        template.read_text(encoding="utf-8")
        .replace("intercept:  ", "intercept: 0.05 ")
        .replace("slope:  ", "slope: 3.0 ")
    )
    (tmp_path / "experiment.yaml").write_text(filled, encoding="utf-8")
    config = load_config(tmp_path / "experiment.yaml")
    assert (config.anomaly.window_s, config.method_a.n_edge_points, config.method_b.min_points) == (180, 3, 6)
    assert (config.method_b.min_r2, config.residual.x_factor, config.residual.reference_value) == (
        0.98,
        "preinc_time_h",
        0,
    )


def test_write_config_from_form_values(tmp_path):
    fields = {
        "signal_type": "absorbance", "signal_unit": "A", "intercept": "0.052", "slope": "2.8",
        "concentration_unit": "mM", "report_unit": "uM", "window_s": 120, "min_drop": "",
    }  # fmt: skip
    config = write_config(tmp_path / "experiment.yaml", fields)
    assert config.standard_curve.slope == 2.8 and config.standard_curve.slope_unit == "A/mM"
    assert (config.anomaly.window_s, config.method_a.window_s, config.anomaly.min_drop) == (120, 120, 0.003)
    reloaded = load_config(tmp_path / "experiment.yaml")
    assert reloaded == config


def test_write_config_rejects_missing_curve_and_removes_file(tmp_path):
    fields = {"signal_type": "absorbance", "signal_unit": "A", "intercept": "", "slope": "", "concentration_unit": "mM"}
    with pytest.raises(ValueError, match="standard_curve 未填写"):
        write_config(tmp_path / "experiment.yaml", fields)
    assert not (tmp_path / "experiment.yaml").exists()
    with pytest.raises(ValueError, match="min_drop"):
        write_config(
            tmp_path / "f.yaml",
            {**fields, "signal_type": "fluorescence", "signal_unit": "RFU", "intercept": "0", "slope": "1"},
        )


def test_write_config_for_concentration_signal(tmp_path):
    config = write_config(
        tmp_path / "c.yaml", {"signal_type": "concentration", "concentration_unit": "uM", "min_drop": "0.5"}
    )
    assert config.standard_curve is None and config.data_concentration_unit == "uM"


def test_colab_tutorials_exist_in_three_languages_with_matching_structure():
    notebooks = {
        lang: json.loads((ROOT / "notebooks" / f"colab_tutorial.{lang}.ipynb").read_text(encoding="utf-8"))
        for lang in ("zh", "en", "ja")
    }
    kinds = {lang: [c["cell_type"] for c in nb["cells"]] for lang, nb in notebooks.items()}
    assert kinds["zh"] == kinds["en"] == kinds["ja"]
    code = {
        lang: ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"] for lang, nb in notebooks.items()
    }
    for lang in ("zh", "en", "ja"):
        joined = "\n".join(code[lang])
        assert f'LANG = "{lang}"' in joined and f"message_{lang}" in joined
    assert "Anomaly report" in texts["en"] and "異常レポート" in texts["ja"] and "异常报告" in texts["zh"]
    assert "<b>Figure 5. Heat map of residual activity" in texts["en"]
    assert "残存活性ヒートマップ" in texts["ja"]
    english = re.sub(r"<pre>.*?</pre>|中文|日本語", "", texts["en"], flags=re.S)
    assert not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", english)
    assert re.search(r"[\u3040-\u30ff]", texts["ja"]) and not re.search(r"[\u3040-\u30ff]", texts["zh"])
    figures = len(list((out / "figures").glob("*.png")))
    for text in texts.values():
        assert text.count("<figcaption>") == figures and "<figcaption></figcaption>" not in text
        assert "report.zh.html" in text and "report.en.html" in text and "report.ja.html" in text
    saved = pd.read_csv(out / "03_warnings.csv")
    assert {"message_zh", "message_en", "message_ja"} <= set(saved.columns)
    assert saved["message_en"].notna().all() and saved["message_ja"].notna().all()


def test_every_text_has_three_nonempty_translations():
    from enzyme_assay.texts import LANGUAGES, TEXTS

    for key, values in TEXTS.items():
        assert len(values) == len(LANGUAGES) and all(v.strip() for v in values), key


def test_report_is_written_without_figures(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    analyze(tmp_path, make_figures=False)
    assert "--no-figures" in (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    assert "--no-figures" in (tmp_path / "out" / "report.en.html").read_text(encoding="utf-8")


def test_infeasible_method_a_window_stops_before_running(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    (tmp_path / "experiment.yaml").write_text(CONFIG + "method_a: {window_s: 60}\n", encoding="utf-8")
    with pytest.raises(ValueError) as error:
        analyze(tmp_path)
    message = str(error.value)
    assert "method_a.window_s=60 s" in message and "至少需要 6 个读数点" in message
    assert "增大到至少 100 s" in message and "pre0h/sample-1" in message
    assert not (tmp_path / "out" / "04_replicate_activity.csv").exists()


def test_infeasible_anomaly_window_and_method_b_points_are_reported_together(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 1.0})
    config = CONFIG + "anomaly: {window_s: 20}\nmethod_b: {min_points: 40}\n"
    (tmp_path / "experiment.yaml").write_text(config, encoding="utf-8")
    with pytest.raises(ValueError) as error:
        analyze(tmp_path)
    message = str(error.value)
    assert "anomaly.window_s=20 s" in message and "method_b.min_points=40" in message
    assert "不超过 16" in message


def test_flat_sample_is_nd_with_zero_activity_and_counted_in_mean(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 0.0})
    result = analyze(tmp_path, make_figures=True)
    wells = result["replicates"].query("run_id == 'pre1h'")
    assert (wells["status_B"] == "ND").all() and (wells["activity_B"] == 0).all()
    row = residual_row(result, "B", 1.0)
    assert row["n"] == 3 and row["n_nd"] == 3 and row["mean"] == 0
    assert row["status"] == "ND" and row["residual_pct"] == 0
    assert not result["warnings"]["category"].str.contains("Method_B_NC").any()
    svg = (tmp_path / "out" / "figures" / "fig6_residual_rate.svg").read_text(encoding="utf-8")
    assert "ND = no activity detected" in svg


def test_active_but_nonlinear_sample_is_nc_not_nd(tmp_path):
    step = {(1, f"sample-{i}"): (lambda t: 0.045 + 0.02 * (t > 150)) for i in (1, 2, 3)}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=step)
    result = analyze(tmp_path, make_figures=True)
    wells = result["replicates"].query("run_id == 'pre1h'")
    assert (wells["status_B"] == "NC_no_linear_interval").all() and wells["activity_B"].isna().all()
    row = residual_row(result, "B", 1.0)
    assert row["status"] == "NC" and pd.isna(row["residual_pct"]) and row["n"] == 0
    assert "Method_B_NC" in set(result["warnings"]["category"])
    figures = tmp_path / "out" / "figures"
    heatmap = (figures / "fig6_residual_rate.svg").read_text(encoding="utf-8")
    assert "NC = not computable" in heatmap and "ND = no activity detected" not in heatmap
    fit = next(figures.glob("fig2_fit_*.svg")).read_text(encoding="utf-8")
    assert "NC = not computable" in fit
    assert "Method_B_NC" in (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")


def test_every_figure_in_report_has_a_script_generated_legend(tmp_path):
    step = {(1, f"sample-{i}"): (lambda t: 0.045 + 0.02 * (t > 150)) for i in (1, 2, 3)}
    write_dataset(tmp_path, {0: 2.0, 1: 1.0}, sample_overrides=step)
    analyze(tmp_path, make_figures=True)
    text = (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    figures = len(list((tmp_path / "out" / "figures").glob("*.png")))
    assert text.count("<figcaption>") == figures and "<figcaption></figcaption>" not in text
    for expected in (
        "Figure 1　反应动力学曲线",
        "Figure 2　拟合区间诊断",
        "Figure 3　累计产物释放量",
        "Figure 4　催化速率",
    ):
        assert expected in text
    assert "Figure 5　累计产物释放量的残余活性热图" in text and "Figure 6　催化速率的残余活性热图" in text
    assert "<b>NC</b>（无法计算）" in text and "不表示没有活性" in text
    assert "误差棒为样本标准差" in text and "窗口 0–180 s" in text


def test_legend_reports_nd_only_when_present(tmp_path):
    write_dataset(tmp_path, {0: 2.0, 1: 0.0})
    analyze(tmp_path, make_figures=True)
    text = (tmp_path / "out" / "report.zh.html").read_text(encoding="utf-8")
    assert "<b>ND</b>（未检出活性）" in text and "空心圆（位于 0）" in text
    assert "红色 ×" not in text


def test_default_template_requires_standard_curve_and_matches_defaults(tmp_path):
    template = ROOT / "templates" / "experiment.yaml"
    with pytest.raises(ValueError, match="standard_curve 未填写"):
        load_config(template)
    filled = (
        template.read_text(encoding="utf-8")
        .replace("intercept:  ", "intercept: 0.05 ")
        .replace("slope:  ", "slope: 3.0 ")
    )
    (tmp_path / "experiment.yaml").write_text(filled, encoding="utf-8")
    config = load_config(tmp_path / "experiment.yaml")
    assert (config.anomaly.window_s, config.method_a.n_edge_points, config.method_b.min_points) == (180, 3, 6)
    assert (config.method_b.min_r2, config.residual.x_factor, config.residual.reference_value) == (
        0.98,
        "preinc_time_h",
        0,
    )


def test_write_config_from_form_values(tmp_path):
    fields = {
        "signal_type": "absorbance", "signal_unit": "A", "intercept": "0.052", "slope": "2.8",
        "concentration_unit": "mM", "report_unit": "uM", "window_s": 120, "min_drop": "",
    }  # fmt: skip
    config = write_config(tmp_path / "experiment.yaml", fields)
    assert config.standard_curve.slope == 2.8 and config.standard_curve.slope_unit == "A/mM"
    assert (config.anomaly.window_s, config.method_a.window_s, config.anomaly.min_drop) == (120, 120, 0.003)
    reloaded = load_config(tmp_path / "experiment.yaml")
    assert reloaded == config


def test_write_config_rejects_missing_curve_and_removes_file(tmp_path):
    fields = {"signal_type": "absorbance", "signal_unit": "A", "intercept": "", "slope": "", "concentration_unit": "mM"}
    with pytest.raises(ValueError, match="standard_curve 未填写"):
        write_config(tmp_path / "experiment.yaml", fields)
    assert not (tmp_path / "experiment.yaml").exists()
    with pytest.raises(ValueError, match="min_drop"):
        write_config(
            tmp_path / "f.yaml",
            {**fields, "signal_type": "fluorescence", "signal_unit": "RFU", "intercept": "0", "slope": "1"},
        )


def test_write_config_for_concentration_signal(tmp_path):
    config = write_config(
        tmp_path / "c.yaml", {"signal_type": "concentration", "concentration_unit": "uM", "min_drop": "0.5"}
    )
    assert config.standard_curve is None and config.data_concentration_unit == "uM"


def test_colab_tutorials_exist_in_three_languages_with_matching_structure():
    notebooks = {
        lang: json.loads((ROOT / "notebooks" / f"colab_tutorial.{lang}.ipynb").read_text(encoding="utf-8"))
        for lang in ("zh", "en", "ja")
    }
    kinds = {lang: [c["cell_type"] for c in nb["cells"]] for lang, nb in notebooks.items()}
    assert kinds["zh"] == kinds["en"] == kinds["ja"]
    code = {
        lang: ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"] for lang, nb in notebooks.items()
    }
    for lang in ("zh", "en", "ja"):
        assert any(
            f'LANG = "{lang}"' in cell and f"message_{lang}" in cell or f'LANG = "{lang}"' in cell
            for cell in code[lang]
        )
    assert "Anomaly report" in "".join("".join(c["source"]) for c in notebooks["en"]["cells"])
    assert "異常レポート" in "".join("".join(c["source"]) for c in notebooks["ja"]["cells"])
