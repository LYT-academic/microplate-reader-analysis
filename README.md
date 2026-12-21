# microplate-reader-analysis

酶活性（吸光度 / 荧光）微孔板数据分析与可视化。设计、决策与验收标准见 `PROJECT.md`。

## 用法

```bash
mamba env create -f environment.yml
export PYTHONPATH=src
python -m enzyme_assay validate --readings readings.csv --layout layout.csv --config experiment.yaml
python -m enzyme_assay run --readings readings.csv --layout layout.csv --config experiment.yaml --out results/
```

示例见 `examples/synthetic_assay/`，完整流程见 `./run_example.sh`。

## 输入

| 文件 | 内容 |
|---|---|
| `readings.csv` | `run_id, well, time_s, signal`，每行一个读数，时间可不等间隔 |
| `layout.csv` / `.xlsx` | 每孔一行：`run_id, well, role(sample/blank), sample_id, replicate, enzyme, enzyme_conc, enzyme_conc_unit, preinc_time_h, preinc_temp_C, preinc_pH, reaction_temp_C, reaction_pH, blank_group`，可追加 `x_` 前缀列 |
| `experiment.yaml` | 信号类型、标准曲线、异常检测与两种方法的参数、残余活性设置 |

blank 孔 `role=blank`，不含酶；样品用 `blank_group` 指向其 blank 对照。

## 输出

运行后在输出目录生成 `report.zh.html`、`report.en.html`、`report.ja.html`（内容相同的中、英、日三个版本；处理方法、公式、异常报告、结果摘要、图与文件清单）、`01`–`06` 编号的 CSV、`run_info.json` 和 `figures/`（PNG 与可编辑 SVG）。

## Colab 教程

面向没有本地环境的学生：把输入文件放入 Google Drive 文件夹，在 Colab 中挂载 Drive 读取，结果写回同一文件夹。按语言选择：

| 语言 | 教程 |
|---|---|
| 中文 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.zh.ipynb) |
| English | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.en.ipynb) |
| 日本語 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.ja.ipynb) |

教程提供表单单元格，学生填写信号类型、单位、标准曲线等数字后自动生成 `experiment.yaml` 并保存到 Drive 文件夹，其余参数用默认值；默认模板在 `templates/experiment.yaml`，需要改动其他参数时参考。三个 notebook 由 `notebooks/build_colab_tutorial.py` 生成，修改教程请改该脚本后重新运行。
