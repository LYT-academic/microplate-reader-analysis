# microplate-reader-analysis

[English](README.md) | [中文](README.zh.md) | **日本語**

酵素活性（吸光度 / 蛍光）のマイクロプレートデータの解析と可視化：異常検出、blank 補正、2 種類の活性指標、基準条件に対する残存活性、論文品質の図、中国語・英語・日本語の 3 言語レポートの自動生成。設計上の決定と受け入れ基準は `PROJECT.md`（中国語）にあります。

## クイックスタート

ローカル環境がない学生は Colab チュートリアルを使います（データは Google Drive から読み込み）。

| 言語 | チュートリアル |
|---|---|
| 日本語 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.ja.ipynb) |
| English | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.en.ipynb) |
| 中文 | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LYT-academic/microplate-reader-analysis/blob/main/notebooks/colab_tutorial.zh.ipynb) |

ローカルでの使用：

```bash
mamba env create -f environment.yml
export PYTHONPATH=src
python -m enzyme_assay validate --readings readings.csv --layout layout.csv --config experiment.yaml
python -m enzyme_assay run --readings readings.csv --layout layout.csv --config experiment.yaml --out results/
```

例題は `examples/synthetic_assay/`（合成データ）にあり、`./run_example.sh` で全工程を実行、`./run_tests.sh` で静的チェックとテストを実行します。端末の出力は英語です。

## 入力

| ファイル | 内容 |
|---|---|
| `readings.csv` | `run_id, well, time_s, signal`。1 行に 1 測定値、時間間隔は不等でもよい |
| `layout.csv` / `.xlsx` | 1 ウェル 1 行：`run_id, well, role(sample/blank), sample_id, replicate, enzyme, enzyme_conc, enzyme_conc_unit, preinc_time_h, preinc_temp_C, preinc_pH, reaction_temp_C, reaction_pH, blank_group`。`x_` で始まる列でカスタム因子を追加できる |
| `experiment.yaml` | シグナル種別、検量線、異常検出と 2 つの方法のパラメータ、残存活性の設定。コメント付きの既定テンプレートは `templates/experiment.yaml` |

blank ウェルは `role=blank` で酵素を含みません。サンプルは `blank_group` で対応する blank 対照を指します。

## 方法の概要

1. **異常検出**：反応ウィンドウ内で生シグナルが下降し続けるウェルを除外して報告します。
2. **blank 補正**：同じ `blank_group` の blank ウェルの平均（時間で補間）を差し引きます。
3. **Method A**：累積生成物量 = ウィンドウ末尾 k 点の平均 − 先頭 k 点の平均。負の濃度は先に 0 とします。
4. **Method B**：触媒速度 = 最長の直線区間（`min_points` 点以上、R² ≥ `min_r2`）の傾き。
5. **残存活性**：各条件の基準水準（既定は前培養 0 h）に対する百分率。誤差は一次伝播で求めます。
6. **ステータス**：ND は活性未検出（0 として算入）、NC は計算不能（算入せず、活性がないことを意味しない）。除外されたウェルは異常レポートに記載されます。

各実行の実際のパラメータを代入した数式がレポートに記載されます。

## 出力

出力フォルダには、`report.ja.html`、`report.zh.html`、`report.en.html`（3 言語で内容は同一：処理方法、数式、異常レポート、結果の要約、凡例付きの図、ファイル一覧）、番号付き CSV `01`–`06`、`run_info.json`（入力のハッシュ、設定、バージョン）、`figures/`（PNG と編集可能な SVG）が含まれます。

## Colab チュートリアル

チュートリアルでは、このリポジトリからパッケージをインストールして例題を実行し、続いて Google Drive のフォルダにあるユーザー自身のファイルを解析します。フォームのセルがシグナル種別、単位、検量線から `experiment.yaml` を生成します。3 つのノートブックは `notebooks/build_colab_tutorial.py` で生成されるため、変更はこのスクリプトで行ってください。
