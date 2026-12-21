import json
from pathlib import Path

REPO = "https://github.com/LYT-academic/microplate-reader-analysis.git"
OUT = Path(__file__).with_name("colab_tutorial.ipynb")


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {
        "cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
        "source": text.strip("\n").splitlines(keepends=True),
    }  # fmt: skip


CELLS = [
    md(f"""
# 微孔板酶活性分析教程

本教程在 Google Colab 中运行 `enzyme_assay`，输入读板仪数据，输出异常报告、活性计算结果、残余活性与图。
依次执行各单元格即可。示例为合成数据（`scripts/make_synthetic_example.py` 生成）：EnzymeA 在 30 °C、EnzymeB 在 40 °C 预孵育 0、0.5、1、3 h 后测定活性。数据中含 1 个人为设置的异常 blank 孔，以及 Method B 的 NC 与 ND 情形，用于演示各类状态的报告方式。

仓库：{REPO.removesuffix(".git")}

**流程**：1 安装 → 2 查看输入格式 → 3 检查输入 → 4 运行分析 → 5 阅读示例结果 → 6 从 Google Drive 读取自己的数据并分析 → 7 查看并保存结果\n\n本教程不需要本地 Python 环境，全部在 Colab 云端运行。第 1–5 节用示例数据熟悉流程，第 6–7 节处理自己的数据
"""),
    md("## 1 安装并获取示例数据"),
    code(f"""
!git clone -q {REPO} enzyme-assay-src
!pip install -q ./enzyme-assay-src
EXAMPLE = "enzyme-assay-src/examples/synthetic_assay"
OUT = "results"
"""),
    md("""
## 2 输入文件

分析需要三个文件：

| 文件 | 内容 |
|---|---|
| `readings.csv` | 逐点读数，列 `run_id, well, time_s, signal`。每个 run 为一次独立的读板 |
| `layout.csv`（或 `.xlsx`） | 每个孔的实验条件：`role`（sample/blank）、酶、酶浓度、预孵育时间/温度/pH、反应温度/pH、`blank_group` 等。以 `x_` 开头的列可添加自定义因素 |
| `experiment.yaml` | 信号类型、标准曲线、报告单位、各方法的窗口与阈值、残余活性的 x 因素与基准 |

blank 是实验设计级的无酶对照，样品通过 `blank_group` 指向对应的 blank，与板位置无关。
"""),
    code("""
import pandas as pd

readings = pd.read_csv(f"{EXAMPLE}/readings.csv")
layout = pd.read_csv(f"{EXAMPLE}/layout.csv")
display(readings.head())
display(layout.head(8))
print(open(f"{EXAMPLE}/experiment.yaml", encoding="utf-8").read())
"""),
    md("""
## 3 检查输入

`validate` 在计算前检查结构、反应窗口内的读数点数是否足够、`blank_group` 是否存在。
条件不满足时程序终止并说明原因与应修改的配置项；blank 与样品条件不一致只给出警告。
"""),
    code("""
!python -m enzyme_assay validate --readings {EXAMPLE}/readings.csv --layout {EXAMPLE}/layout.csv --config {EXAMPLE}/experiment.yaml
"""),
    md("## 4 运行分析"),
    code("""
!python -m enzyme_assay run --readings {EXAMPLE}/readings.csv --layout {EXAMPLE}/layout.csv --config {EXAMPLE}/experiment.yaml --out {OUT}
!ls {OUT}
"""),
    md("""
输出目录内容：

- `report.zh.html` / `report.en.html` / `report.ja.html`：处理方法、公式、异常报告、结果摘要、带图注的图、文件清单、复现信息（三种语言内容相同）
- `01_processed_readings.csv` … `06_residual_activity.csv`：各阶段结果
- `figures/`：PNG 与可编辑 SVG
"""),
    md("""
## 5 查看结果

### 5.1 异常报告

`02_anomaly_report.csv` 列出每个孔的异常检测统计量。反应窗口内信号持续下降的孔会被剔除，不参与后续计算。
`03_warnings.csv` 记录不中断程序的警告（blank 条件不一致、Method B 无法计算 NC 等）。
"""),
    code("""
anomalies = pd.read_csv(f"{OUT}/02_anomaly_report.csv")
display(anomalies[anomalies["anomaly_flag"]])
display(pd.read_csv(f"{OUT}/03_warnings.csv")[["category", "subject", "message_zh"]])
"""),
    md("""
### 5.2 残余活性

`residual_pct` 为各条件相对基准水平（默认预孵育 0 h）的活性百分比，`residual_sd_pct` 为误差。
`activity` 中 A 为累计产物释放量，B 为催化速率。`status` 含义：OK 正常；ND 所有重复均未检出活性（0%）；NC 无法计算（不表示没有活性）。
"""),
    code("""
residual = pd.read_csv(f"{OUT}/06_residual_activity.csv")
cols = ["group_label", "activity", "preinc_time_h", "residual_pct", "residual_sd_pct", "status"]
display(residual[residual["activity"].isin(["A", "B"])][cols])
"""),
    md("### 5.3 图"),
    code("""
from IPython.display import Image, display

for name in ("fig1_kinetics", "fig5_residual_accumulated", "fig6_residual_rate"):
    display(Image(f"{OUT}/figures/{name}.png"))
"""),
    md("### 5.4 完整报告（选择语言：`zh`、`en`、`ja`）"),
    code("""
from IPython.display import HTML

LANG = "zh"
HTML(open(f"{OUT}/report.{LANG}.html", encoding="utf-8").read())
"""),
    md("""
## 6 使用自己的数据（从 Google Drive 读取）

1. 在 Google Drive 中新建一个文件夹（例如 `MyDrive/enzyme_assay/exp01`），放入三个文件：
   `readings.csv` 和 `layout.csv`（或 `layout.xlsx`），格式见第 2 节。
   `experiment.yaml` 不需要自己写：在下面的表单中填写信号类型、单位和标准曲线，程序自动生成该文件并保存到同一文件夹。
   表单之外的参数使用默认值；需要修改时，参考仓库中的 `templates/experiment.yaml` 编辑 Drive 中生成的文件。
2. 修改下面单元格中的 `DATA_DIR` 为该文件夹路径，运行后在弹出的窗口中授权访问 Google Drive。
3. 先运行 `validate`。输入有问题时程序会终止并说明原因和应修改的内容，按提示修改 Drive 中的文件后重新运行本节。
"""),
    code("""
from pathlib import Path

from google.colab import drive

drive.mount("/content/drive")
DATA_DIR = Path("/content/drive/MyDrive/enzyme_assay/exp01")
READINGS = DATA_DIR / "readings.csv"
LAYOUT = next(DATA_DIR.glob("layout.*"))
CONFIG = DATA_DIR / "experiment.yaml"
RESULT_DIR = DATA_DIR / "results"
print(sorted(p.name for p in DATA_DIR.iterdir()))
"""),
    md("""
### 填写实验参数

运行下面的表单单元格前，在表单中填写：

- **signal_type**：`absorbance`（吸光度）、`fluorescence`（荧光）、`concentration`（数据已是浓度）
- **signal_unit**：读数的信号单位，例如 `A`、`RFU`（signal_type 为 `concentration` 时不用）
- **intercept、slope**：标准曲线 信号 = intercept + slope × 浓度。slope 的单位为 `信号单位/浓度单位`，例如吸光度 A、浓度 mM 时为 A/mM
- **concentration_unit**：标准曲线中浓度的单位（`concentration` 类型时为数据的浓度单位）
- **report_unit**：结果使用的浓度单位
- **window_s**：反应窗口（s），用于异常检测和 Method A，默认 180
- **min_drop**：异常检测的最小降幅（信号单位）。吸光度留空即用默认 0.003；荧光等其他信号必须填写

intercept 和 slope 不能留空。已有 `experiment.yaml` 且不想覆盖时，取消勾选 `overwrite_config`。
"""),
    code("""
#@title 实验参数表单
signal_type = "absorbance"  #@param ["absorbance", "fluorescence", "concentration"]
signal_unit = "A"  #@param {type:"string"}
intercept = ""  #@param {type:"string"}
slope = ""  #@param {type:"string"}
concentration_unit = "mM"  #@param ["M", "mM", "uM", "nM", "pM"]
report_unit = "uM"  #@param ["M", "mM", "uM", "nM", "pM"]
window_s = 180  #@param {type:"number"}
min_drop = ""  #@param {type:"string"}
overwrite_config = True  #@param {type:"boolean"}

from enzyme_assay.config import write_config

if overwrite_config or not CONFIG.exists():
    write_config(CONFIG, {
        "signal_type": signal_type, "signal_unit": signal_unit, "intercept": intercept, "slope": slope,
        "concentration_unit": concentration_unit, "report_unit": report_unit, "window_s": window_s,
        "min_drop": min_drop,
    })
print(CONFIG.read_text(encoding="utf-8"))
"""),
    code("""
!python -m enzyme_assay validate --readings "{READINGS}" --layout "{LAYOUT}" --config "{CONFIG}"
"""),
    code("""
!python -m enzyme_assay run --readings "{READINGS}" --layout "{LAYOUT}" --config "{CONFIG}" --out "{RESULT_DIR}"
"""),
    md("""
## 7 查看并保存结果

结果直接写入 Google Drive 的 `DATA_DIR/results`，包括三种语言的 `report.*.html`、CSV 和 `figures/`。
在 Drive 中下载 `report.zh.html`（或 `report.en.html`、`report.ja.html`）后用浏览器打开即可，也可在下面直接显示。
"""),
    code("""
from IPython.display import HTML

LANG = "zh"
HTML((RESULT_DIR / f"report.{LANG}.html").read_text(encoding="utf-8"))
"""),
]

notebook = {
    "cells": CELLS,
    "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"}},
    "nbformat": 4,
    "nbformat_minor": 5,
}
OUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
