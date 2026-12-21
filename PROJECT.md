# 项目目标

开发一个开源酶活性数据分析与可视化工具。该工具适用于基于吸光度和荧光的酶活性测定，包括 pNPB、4-MU 等底物体系，用于研究酶的催化活性、热稳定性、pH 稳定性及不同孵育条件下的残余活性。

## 1. 使用方式

提供两个共享核心分析代码的使用入口：

- CLI：研究人员通过终端命令完成数据分析和绘图。
- Google Colab：学生上传 CSV、设置实验参数，即可运行全部分析并下载结果。

## 2. 输入数据

采用通用的长格式 CSV，每行对应一个 reader 测量值。CSV 格式需支持任意数量的酶、温度、pH、酶浓度、孵育时间、重复及 reader 测量点，并允许不等间隔的测量时间。

提供完整的示例 CSV、字段说明及输入模板。

考虑支持以下测量值：

- Absorbance
- Fluorescence / RFU
- 已换算的产物浓度
- 可选的标准曲线及浓度转换参数

## 3. 数据预处理

- 自动检查数据结构、重复、缺失值及 blank 对应关系。
- 按实验条件及 reader 时间进行 blank 校正。
- 保留原始负值参与 blank 校正。
- 对最终计算得到的负催化活性保留数值，并在图中画出催化活性为0的水平线，可以的话0以下的曲线显示为灰色。
- 支持 mM、µM、nM 等浓度单位转换。
- 保留完整的计算记录，使结果能够追溯到原始数据。

## 4. 两种酶活性计算方法

### Method A：累计产物释放量

计算指定反应时间内的净产物释放浓度：

\[
P(t)=C_{\mathrm{corrected}}(t)-C_{\mathrm{corrected}}(0)
\]

反应时长应可设置，例如 3、5 或 10 min。

### Method B：线性区间催化速率

从 reader 时间序列中自动识别稳定的线性反应区间，以减少 lag phase 对速率计算的影响。

初步拟合策略：

- 至少包含 6 个连续测量点。
- 默认 \(R^2\geq0.98\)。
- 要求正斜率。
- 选择符合条件的最长线性区间。
- 对各重复分别进行线性拟合。
- 无合格区间时，按下文“状态定义”区分 ND 与 NC。

拟合阈值及区间选择策略应允许配置。

## 5. 相对活性

对两种活性定义分别计算孵育后的残余活性：

\[
\mathrm{Residual\ activity}(\%)=
\frac{\overline{Activity_t}}
{\overline{Activity_{T0}}}\times100
\]

计算均值、样本标准差及归一化后的误差范围。

同时支持针对最适温度和最适 pH 实验，以最大活性作为 100% 的归一化模式。

## 6. 可视化要求

生成以下科学图表，均支持 PNG 和可编辑 SVG 输出。

### Figure 1：反应动力学曲线

- X 轴：reader 测量时间。
- Y 轴：产物浓度或校正后的信号。
- 不同颜色代表不同预孵育时间。
- 按酶及实验条件分面。

### Figure 2：拟合区间诊断图

- 实线及圆点表示实际测量曲线。
- 虚线表示选定的线性拟合区间。
- 显示拟合区间、斜率、\(R^2\) 和点数。

### Figure 3：累计产物释放量变化曲线

- X 轴：预孵育时间。
- Y 轴：指定反应时间内的净产物释放量。
- 显示 mean ± SD。

### Figure 4：催化速率变化曲线

- X 轴：预孵育时间。
- Y 轴：线性拟合得到的催化速率。
- 显示 mean ± SD。

### Figure 5：累计产物释放量残余活性热图

- T0 归一化为 100%。
- 每个格子显示残余活性百分比，下方以小字号显示误差。
- T0 左侧显示绝对初始活性。

### Figure 6：催化速率残余活性热图

采用与 Figure 5 相同的布局及色标，以便比较两种活性定义。

所有绝对活性汇总图的 Y 轴从零开始。同一种酶的多个条件分面尽量使用统一的 Y 轴范围。

## 7. 项目工程要求

- CLI 与 Colab 共用 Python 分析模块。
- 提供三语 README（`README.md` 英文为主页，`README.zh.md`、`README.ja.md`；首行互相切换链接，三者内容需同步修改）、PROJECT.md、依赖配置及示例数据。
- 导出原始处理记录、重复级计算结果、汇总统计、拟合参数及残余活性 CSV。
- 确保分析具有可复现性。
- 提供面向学生的 Google Colab 教程。

## 8. 设计讨论

上述需求是初步设计。开发前请持续向我提问，明确输入格式、blank 校正策略、标准曲线处理、拟合算法、误差传播、归一化方式及可视化参数。对涉及科学解释的处理规则，应讨论其合理性后再确定。
## 9. 已确认的设计决策

### 输入
- 三文件分离，以 `(run_id, well)` 关联：`readings.csv`（run_id, well, time_s, signal）、`layout.csv` 或 `.xlsx`（板图与实验条件）、`experiment.yaml`（信号类型、标准曲线、分析参数）。
- layout 的条件列：enzyme、enzyme_conc(+unit)、preinc_time_h/temp_C/pH、reaction_temp_C/pH，以及任意 `x_` 前缀的额外因素。`residual.x_factor` 指定残余活性的 x 轴因素，其余条件列共同构成分组。
- 标准曲线 `signal = intercept + slope·C` 全局一条，slope 带单位（A/mM），换算后统一为 `report_unit`（默认 µM）。

### 预处理
- 运行前对配置与数据做可行性检查，不满足即终止并说明原因与应修改的参数：异常检测窗口内每孔至少 3 点；Method A 窗口内每个样品孔至少 2k 点；Method B 每个样品孔总点数不少于 `min_points`。Method B “无合格线性区间”属于数据结果，按状态定义记 ND 或 NC。
- 非致命问题只记警告、不中断：blank 与样品的预孵育/反应条件不一致、blank 外推、仅 1 个 blank 重复、Method B 的 NC、有效重复不足、基准回退；缺失 blank 孔等致命问题仍报错。
- 异常检测先于一切计算：反应窗口（默认 0–180 s）内原始信号线性回归，斜率为负、R² ≥ 0.7 且拟合降幅 ≥ 0.003 A 时整孔剔除（含 blank 孔），记入 `02_anomaly_report.csv`。
- blank 是实验设计级对照（预孵育时不加酶），由 `blank_group` 显式指定，与板无关。同组全部（未剔除的）重复在读数时间上线性插值后取均值，再从样品中减去；记录 blank 的 SD 与 n。线性曲线下截距在做差时抵消。
- 负浓度只在 blank 校正后归零。Method B 使用未归零浓度。

### 活性与残余活性
- Method A：窗口 [0, T] 内，高值 = 末尾 k 点（各自归零后）均值，低值 = 起始 k 点均值，k 默认 3；活性 = max(高 − 低, 0)，保留截断前的 `p_untruncated`。同时输出未归零版本 `activity_A_noclip` 作对照。采用首尾均值而非单点极值，因为单点“后高减前低”在噪声下有向上偏差。
- Method B：整条时间序列上选最长的合格线性区间（≥6 点、R² ≥ 0.98、正斜率）。无合格区间时对整条曲线做线性回归，单侧检验斜率是否显著大于 0（`method_b.activity_alpha`，默认 0.05）。
- **状态定义（ND 只表示没有活性，不表示无法计算）**：
  - `ND`：未检出活性。Method B 中整条曲线无显著正向趋势（p ≥ alpha），activity_B 记 0 并计入均值；残余活性中所有重复均为 ND 的条件记 0%。
  - `NC`：无法计算。有显著正向趋势但没有合格线性区间，activity_B 为空，不进入均值，记入警告；没有有效重复或没有可用基准的残余活性也记 NC。
  - `excluded_anomaly`：被异常检测剔除。
  - 含 ND 或 NC/被剔除重复的条件，热图格内标 `*`，数量见 `05_summary.csv` 的 `n_nd`、`n_nc`、`n_excluded`。
  - 每张出现 ND/NC/excluded 的图（Figure 2、4、5、6）在底部写明其含义；报告的方法节与结果表同样说明。
  - Method A 不使用 ND/NC：负的 P 按零值处理，记为 0 并保留 `p_untruncated`。
- 残余活性 = 均值比 ×100%。T0 指预孵育时长为 0，按“酶 + 除 x 因素外的全部条件”分组，与 run 无关。误差为重复样本 SD 的一阶传播：σ_R = (100/m_ref)·√(s² + (m·s_ref/m_ref)²)；基准自身只含自身 SD。
- 基准均值 ≤ `min_reference_activity`（默认 0）时，回退到 x 升序下第一个均值大于该阈值的水平，输出列 `reference_x`、`reference_fallback`，热图以 † 标注；无可用基准则 ND。

### 示例数据
- 仓库内只含合成数据：`scripts/make_synthetic_example.py`（固定随机种子）生成 `examples/synthetic_assay/`。EnzymeA 预孵育 30 °C、EnzymeB 预孵育 40 °C，预孵育 0、0.5、1、3 h 各为一个 run，各 3 个重复。
- 设置的情形：`pre1h/blank40-2` 信号持续下降（异常剔除）；EnzymeA 全部 OK；EnzymeB 10 nM 各时间点多为 NC（噪声使 R² 达不到阈值）、3 h 出现 ND；EnzymeB 20 nM 在 1 h、3 h 为 NC，残余活性据此出现 NC 与 `NC_no_reference`。
- 用户的实测数据（xlsx）不入库、不公开，原始转换脚本已删除。

## 10. 代码结构

- `src/enzyme_assay/`：`diagnostics.py`（汇总警告）、`texts.py`（报告、图注、警告的全部文本，每个键含 zh/en/ja 三语）、`labels.py`（图中条件名与坐标轴名的发表级写法，如 `Pre-incubation time (h)`；新增 x 因素的显示名在 `COLUMN_NAMES`/`CONDITION_PHRASES` 补充）、`legends.py`（由配置与结果数据确定性生成每张图的图注：轴、颜色/符号、误差定义、阈值、各状态孔数、ND/NC/†/* 含义；不依赖 AI，随运行自动生成）、`report.py`（自包含 HTML 报告，每张图附图注：方法与公式（代入实际参数）、异常报告、结果摘要、图、文件清单及列说明、复现信息）、`config.py`（配置与单位）、`schema.py`（读入与校验）、`design.py`（条件列、分组标签）、`preprocess.py`（换算、异常检测、blank 校正）、`methods.py`（Method A/B）、`residual.py`（汇总与残余活性）、`plots.py`（Figure 1–6，PNG + SVG）、`pipeline.py`、`cli.py`。
- `scripts/make_synthetic_example.py`：生成合成示例数据。
- `templates/experiment.yaml`：带注释的默认配置模板，标准曲线留空，未填写时 `load_config` 报错；Colab 教程用表单单元格调用 `config.write_config` 生成 `experiment.yaml`（仅暴露信号类型、单位、标准曲线、反应窗口、min_drop，其余默认），写入后立即校验，失败则删除文件并报错。
- `examples/synthetic_assay/`：合成示例输入（由脚本生成并入库）。
- `tests/test_e2e.py`：端到端集成测试（合成数据校验已知速率、异常剔除、基准回退、xlsx 板图、CLI 出图；合成示例）。
- 输出：`01_processed_readings.csv`、`02_anomaly_report.csv`（逐孔检测）、`03_warnings.csv`（不中断的警告）、`04_replicate_activity.csv`（含拟合参数）、`05_summary.csv`、`06_residual_activity.csv`、`run_info.json`（输入哈希、配置、版本）、`figures/`、`report.zh.html`/`report.en.html`/`report.ja.html`。`03_warnings.csv` 的说明列为 `message_zh`/`message_en`/`message_ja`。图内文字固定为英文，三个报告共用同一批图。命令行（`run`、`validate`）的所有终端输出与报错统一为英文，不随报告语言变化。

## 11. 执行

- `./run_example.sh`：生成合成示例、校验、分析，输出到 `results/synthetic_assay`。
- `./run_tests.sh`：ruff 与 pytest。
- 环境：`ENV_NAME`（默认 `pet`）；`environment.yml` 描述全新环境。

## 12. 验收标准

- `./run_tests.sh` 全部通过。
- 合成数据中恢复的速率与残余活性与设定值一致（测试中容差 3%）。
- 合成示例仅剔除设置的异常孔，T0 基准处残余活性为 100%。

## 13. 待办

- Colab 教程已完成：`notebooks/colab_tutorial.{zh,en,ja}.ipynb` 三个语言版本，由 `notebooks/build_colab_tutorial.py` 一次生成（说明文字三语并列，代码单元相同，仅 `LANG` 与警告列 `message_<lang>` 随语言变化）；修改教程只改该脚本。
- 最适温度/pH 的“最大活性为 100%”归一化模式：是否需要尚未确定，暂不实现（已移除相关代码与配置项）。
- Method A 的“先检测增长区段”可选模式（已讨论，默认关闭，未实现）。

## 14 多语言与图形标注约定

- 每次运行生成中、英、日三个报告；新增任何报告、图注或警告文字必须在 `texts.py` 同时写三种语言（`test_every_text_has_three_nonempty_translations` 检查）。
- Figure 1 在 y = 0 处绘灰色虚线（浓度 0 基线）。Figure 5/6 的基准列写 `T0 = 数值`；回退时写实际所用水平，如 `T0.5 = 数值†`。
- 图中不出现 `preinc_temp_C` 等代码列名，统一经 `labels.py` 转换；`group_label` 同样使用该写法。
