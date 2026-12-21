# microplate-reader-analysis

[English](README.md) | **中文** | [日本語](README.ja.md)

酶活性（吸光度 / 荧光）微孔板数据的分析与可视化：异常检测、blank 校正、两种活性指标、相对基准条件的残余活性、发表级图形，并自动生成中、英、日三语报告。设计决策与验收标准见 `PROJECT.md`。

## 快速开始

没有本地环境的学生使用 Colab 教程（数据从 Google Drive 读取）：

| 语言 | 教程 |
|---|---|
| 中文 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.zh.ipynb) |
| English | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.en.ipynb) |
| 日本語 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.ja.ipynb) |

本地使用：

```bash
mamba env create -f environment.yml
export PYTHONPATH=src
python -m enzyme_assay validate --readings readings.csv --layout layout.csv --config experiment.yaml
python -m enzyme_assay run --readings readings.csv --layout layout.csv --config experiment.yaml --out results/
```

示例见 `examples/synthetic_assay/`（合成数据），`./run_example.sh` 运行完整流程，`./run_tests.sh` 执行静态检查和测试。终端输出为英文。

## 输入

| 文件 | 内容 |
|---|---|
| `readings.csv` | `run_id, well, time_s, signal`，每行一个读数，时间可不等间隔 |
| `layout.csv` / `.xlsx` | 每孔一行：`run_id, well, role(sample/blank), sample_id, replicate, enzyme, enzyme_conc, enzyme_conc_unit, preinc_time_h, preinc_temp_C, preinc_pH, reaction_temp_C, reaction_pH, blank_group`，可追加 `x_` 前缀列作为自定义因素 |
| `experiment.yaml` | 信号类型、标准曲线、异常检测与两种方法的参数、残余活性设置。带注释的默认模板在 `templates/experiment.yaml` |

blank 孔 `role=blank`，不含酶；样品用 `blank_group` 指向其 blank 对照。

## 方法概要

1. **异常检测**：反应窗口内原始信号持续下降的孔被剔除并报告。
2. **blank 校正**：减去同一 `blank_group` 的 blank 孔均值（按时间插值）。
3. **Method A**：累计产物释放量 = 窗口末尾 k 点均值 − 起始 k 点均值，先将负浓度归零。
4. **Method B**：催化速率 = 最长线性区间（至少 `min_points` 点，R² ≥ `min_r2`）的斜率。
5. **残余活性**：各条件相对基准水平（默认预孵育 0 h）的百分比，误差按一阶传播。
6. **状态**：ND 表示未检出活性（按 0 计入）；NC 表示无法计算（不计入，不表示没有活性）；被剔除的孔列入异常报告。

各次运行代入实际参数的公式写入报告。

## 输出

输出目录包含 `report.zh.html`、`report.en.html`、`report.ja.html`（内容相同的三语报告：处理方法、公式、异常报告、结果摘要、带图注的图、文件清单）、编号 `01`–`06` 的 CSV、`run_info.json`（输入哈希、配置、版本）和 `figures/`（PNG 与可编辑 SVG）。

## Colab 教程

教程从本仓库安装程序、运行示例，再分析用户放在 Google Drive 文件夹中的文件。表单单元格根据信号类型、单位和标准曲线生成 `experiment.yaml`。三个 notebook 由 `notebooks/build_colab_tutorial.py` 生成，修改教程请改该脚本。
