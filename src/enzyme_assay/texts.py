LANGUAGES = ("zh", "en", "ja")
LANGUAGE_NAMES = {"zh": "中文", "en": "English", "ja": "日本語"}
HTML_LANG = {"zh": "zh-CN", "en": "en", "ja": "ja"}

TEXTS = {
    "title": ("酶活性分析报告", "Enzyme Activity Analysis Report", "酵素活性解析レポート"),
    "meta": (
        "生成时间 {stamp}　信号类型 {signal_type}　报告单位 {unit}",
        "Generated {stamp} · signal type {signal_type} · report unit {unit}",
        "生成日時 {stamp}　シグナル種別 {signal_type}　レポート単位 {unit}",
    ),
    "h_design": ("1 实验概览", "1 Experiment overview", "1 実験の概要"),
    "h_methods": ("2 数据处理方法", "2 Data processing methods", "2 データ処理方法"),
    "h_anomaly": ("3 异常报告", "3 Anomaly report", "3 異常レポート"),
    "h_results": ("4 结果摘要", "4 Result summary", "4 結果の要約"),
    "h_figures": ("5 图", "5 Figures", "5 図"),
    "h_files": ("6 输出文件清单", "6 Output files", "6 出力ファイル一覧"),
    "h_repro": ("7 复现信息", "7 Reproducibility", "7 再現情報"),
    "none": ("无。", "None.", "なし。"),
    "design_summary": (
        "共 {runs} 个 run、{wells} 个孔（其中 {samples} 个样品孔）、{groups} 个实验条件组；异常剔除 {flagged} 个孔。",
        "{runs} runs, {wells} wells ({samples} sample wells), {groups} condition groups; {flagged} wells excluded as anomalous.",
        "{runs} 個の run、{wells} ウェル（うちサンプルウェル {samples}）、{groups} 個の条件グループ。異常として除外したウェル: {flagged}。",
    ),
    "col_group": ("条件组", "Condition group", "条件グループ"),
    "col_wells": ("样品孔数", "Sample wells", "サンプルウェル数"),
    "col_runs": ("run 数", "Runs", "run 数"),
    # ---- methods ----
    "m_curve_conc": (
        "信号已是浓度（{data_unit}），仅做单位换算至 {unit}。",
        "The signal is already a concentration ({data_unit}); it is only converted to {unit}.",
        "シグナルは既に濃度（{data_unit}）であり、{unit} への単位換算のみを行う。",
    ),
    "m_curve_std": (
        "标准曲线 <i>S</i> = {intercept:g} + {slope:g}·<i>C</i>（<i>S</i> 单位 {signal_unit}，<i>C</i> 单位 {c_unit}，斜率单位 {slope_unit}）。"
        "<div class='formula'><i>C</i><sub>raw</sub> = (<i>S</i> − {intercept:g}) / {slope:g}，随后换算为 {unit}</div>",
        "Standard curve <i>S</i> = {intercept:g} + {slope:g}·<i>C</i> (<i>S</i> in {signal_unit}, <i>C</i> in {c_unit}, slope unit {slope_unit})."
        "<div class='formula'><i>C</i><sub>raw</sub> = (<i>S</i> − {intercept:g}) / {slope:g}, then converted to {unit}</div>",
        "検量線 <i>S</i> = {intercept:g} + {slope:g}·<i>C</i>（<i>S</i> の単位 {signal_unit}、<i>C</i> の単位 {c_unit}、傾きの単位 {slope_unit}）。"
        "<div class='formula'><i>C</i><sub>raw</sub> = (<i>S</i> − {intercept:g}) / {slope:g}。その後 {unit} に換算する</div>",
    ),
    "m_1": ("1 信号换算", "1 Signal conversion", "1 シグナルの換算"),
    "m_2": ("2 异常检测", "2 Anomaly detection", "2 異常検出"),
    "m_2_body": (
        "<p>对每个孔（样品与 blank）在反应窗口 0–{window:g} s 内的原始信号做线性回归。同时满足下列条件时整孔剔除，"
        "不参与 blank 均值、Method A/B 及后续统计：</p>"
        "<div class='formula'>斜率 &lt; 0，且 <i>R</i>² ≥ {r2:g}，且 拟合降幅 = −斜率 × 窗口跨度 ≥ {drop:g}（信号单位）</div>"
        "<p>运行前检查每个孔在窗口内至少有 3 个读数点，不满足时终止并提示修改配置。仅斜率为负不触发，以避免失活样品的随机噪声被误报。</p>",
        "<p>For every well (sample and blank), the raw signal in the reaction window 0–{window:g} s is regressed linearly. "
        "A well is excluded entirely when all of the following hold, and it takes no part in the blank mean, Method A/B or later statistics:</p>"
        "<div class='formula'>slope &lt; 0, and <i>R</i>² ≥ {r2:g}, and fitted drop = −slope × window span ≥ {drop:g} (signal units)</div>"
        "<p>Before the run, every well is checked for at least 3 readings inside the window; otherwise the run stops and asks for a configuration change. "
        "A negative slope alone does not trigger exclusion, so that random noise of inactive samples is not reported falsely.</p>",
        "<p>各ウェル（サンプルおよび blank）について、反応ウィンドウ 0–{window:g} s の生シグナルを線形回帰する。"
        "以下をすべて満たすウェルは丸ごと除外し、blank 平均・Method A/B・以降の統計に使用しない。</p>"
        "<div class='formula'>傾き &lt; 0 かつ <i>R</i>² ≥ {r2:g} かつ 回帰上の低下量 = −傾き × ウィンドウ幅 ≥ {drop:g}（シグナル単位）</div>"
        "<p>実行前に、各ウェルがウィンドウ内に 3 点以上の測定値を持つことを確認し、満たさない場合は停止して設定の修正を求める。"
        "傾きが負であるだけでは除外せず、失活サンプルのランダムノイズの誤検出を避ける。</p>",
    ),
    "m_3": ("3 blank 校正", "3 Blank correction", "3 blank 補正"),
    "m_3_body": (
        "<p>blank 为实验设计级对照（预孵育时不加酶），样品通过 <code>blank_group</code> 指向对应 blank。同一 blank_group 的全部未剔除 blank 孔"
        "在样品的读数时间上做线性插值，取均值后相减：</p>"
        "<div class='formula'><i>C</i><sub>corr</sub>(<i>t</i>) = <i>C</i><sub>raw</sub>(<i>t</i>) − mean<sub><i>j</i></sub> <i>C</i><sub>blank,<i>j</i></sub>(<i>t</i>)</div>"
        "<p>负值保留在 <i>C</i><sub>corr</sub> 中，用于 Method B 与诊断图。线性标准曲线下截距在做差时抵消。</p>",
        "<p>The blank is a design-level control (no enzyme during pre-incubation); samples refer to it through <code>blank_group</code>. "
        "All non-excluded blank wells of the same blank_group are linearly interpolated at the sample's reading times, averaged, and subtracted:</p>"
        "<div class='formula'><i>C</i><sub>corr</sub>(<i>t</i>) = <i>C</i><sub>raw</sub>(<i>t</i>) − mean<sub><i>j</i></sub> <i>C</i><sub>blank,<i>j</i></sub>(<i>t</i>)</div>"
        "<p>Negative values are kept in <i>C</i><sub>corr</sub> and used for Method B and the diagnostic figures. With a linear standard curve the intercept cancels in the subtraction.</p>",
        "<p>blank は実験デザイン単位の対照（前培養時に酵素を加えない）であり、サンプルは <code>blank_group</code> で対応する blank を指す。"
        "同一 blank_group の除外されていない blank ウェルを、サンプルの測定時刻で線形補間して平均し、差し引く。</p>"
        "<div class='formula'><i>C</i><sub>corr</sub>(<i>t</i>) = <i>C</i><sub>raw</sub>(<i>t</i>) − mean<sub><i>j</i></sub> <i>C</i><sub>blank,<i>j</i></sub>(<i>t</i>)</div>"
        "<p>負値は <i>C</i><sub>corr</sub> に保持し、Method B と診断図に用いる。検量線が直線であるため、差し引きで切片は相殺される。</p>",
    ),
    "m_4": ("4 Method A：累计产物释放量", "4 Method A: accumulated product release", "4 Method A：累積生成物量"),
    "m_4_body": (
        "<p>在窗口 0–{window:g} s 内，先将 <i>C</i><sub>corr</sub> 的负值归零：<i>C</i><sup>+</sup> = max(<i>C</i><sub>corr</sub>, 0)。"
        "取窗口起始 {k} 点和末尾 {k} 点：</p>"
        "<div class='formula'><i>P</i> = mean(<i>C</i><sup>+</sup><sub>末 {k} 点</sub>) − mean(<i>C</i><sup>+</sup><sub>首 {k} 点</sub>)；Activity<sub>A</sub> = max(<i>P</i>, 0)</div>"
        "<p>高值在低值之后由时间顺序保证。运行前检查每个样品孔在窗口内至少有 {two_k} 点，不满足时终止并提示修改配置。"
        "零值处理前的 <i>P</i> 保存在 <code>p_untruncated</code>。未归零的对照结果保存在 <code>activity_A_noclip</code>。</p>",
        "<p>Within the window 0–{window:g} s, negative values of <i>C</i><sub>corr</sub> are first set to 0: <i>C</i><sup>+</sup> = max(<i>C</i><sub>corr</sub>, 0). "
        "The first {k} and the last {k} points of the window are used:</p>"
        "<div class='formula'><i>P</i> = mean(<i>C</i><sup>+</sup><sub>last {k}</sub>) − mean(<i>C</i><sup>+</sup><sub>first {k}</sub>); Activity<sub>A</sub> = max(<i>P</i>, 0)</div>"
        "<p>The time order guarantees that the high value follows the low value. Before the run, every sample well is checked for at least {two_k} points in the window; "
        "otherwise the run stops and asks for a configuration change. <i>P</i> before truncation at 0 is stored in <code>p_untruncated</code>. "
        "The result without clipping negative concentrations is stored in <code>activity_A_noclip</code>.</p>",
        "<p>ウィンドウ 0–{window:g} s 内で、まず <i>C</i><sub>corr</sub> の負値を 0 にする: <i>C</i><sup>+</sup> = max(<i>C</i><sub>corr</sub>, 0)。"
        "ウィンドウの先頭 {k} 点と末尾 {k} 点を用いる。</p>"
        "<div class='formula'><i>P</i> = mean(<i>C</i><sup>+</sup><sub>末尾 {k} 点</sub>) − mean(<i>C</i><sup>+</sup><sub>先頭 {k} 点</sub>)；Activity<sub>A</sub> = max(<i>P</i>, 0)</div>"
        "<p>高値が低値より後になることは時間順で保証される。実行前に、各サンプルウェルがウィンドウ内に {two_k} 点以上を持つことを確認し、"
        "満たさない場合は停止して設定の修正を求める。0 で打ち切る前の <i>P</i> は <code>p_untruncated</code> に、"
        "負濃度を 0 にしない対照結果は <code>activity_A_noclip</code> に保存する。</p>",
    ),
    "m_5": (
        "5 Method B：线性区间催化速率",
        "5 Method B: catalytic rate in the linear interval",
        "5 Method B：直線区間の触媒速度",
    ),
    "m_5_body": (
        "<p>在每个孔 <i>C</i><sub>corr</sub>（未归零）的完整时间序列上，枚举所有至少 {points} 个连续点的区间做最小二乘线性拟合，"
        "保留满足 <i>R</i>² ≥ {r2:g} 且斜率 &gt; 0 的区间，选择最长者（等长时取 <i>R</i>² 最高）。</p>"
        "<div class='formula'>Activity<sub>B</sub> = 斜率 × 60（{unit}/min）</div>"
        "<p>没有合格区间时，对整条曲线做线性回归并检验斜率是否显著大于 0（单侧 p，阈值 {alpha:g}）：</p>"
        "<ul><li><b>ND</b>（未检出活性）：p ≥ {alpha:g}。Activity<sub>B</sub> 记为 0，作为有效重复计入均值。</li>"
        "<li><b>NC</b>（无法计算）：p &lt; {alpha:g}，即存在显著正向趋势，但没有满足 R² 与点数阈值的线性区间。"
        "该重复没有数值，不进入均值，并记入警告。NC 不表示没有活性。</li></ul>",
        "<p>On the full time series of <i>C</i><sub>corr</sub> (not clipped) of each well, every interval of at least {points} consecutive points is fitted by least squares. "
        "Intervals with <i>R</i>² ≥ {r2:g} and positive slope are kept, and the longest one is chosen (the highest <i>R</i>² among equal lengths).</p>"
        "<div class='formula'>Activity<sub>B</sub> = slope × 60 ({unit}/min)</div>"
        "<p>When no interval qualifies, the whole curve is regressed and the slope is tested for being significantly greater than 0 (one-sided p, threshold {alpha:g}):</p>"
        "<ul><li><b>ND</b> (not detected, no activity): p ≥ {alpha:g}. Activity<sub>B</sub> is set to 0 and counted as a valid replicate in the mean.</li>"
        "<li><b>NC</b> (not computable): p &lt; {alpha:g}, i.e. a significant positive trend exists but no linear interval meets the R² and point-count thresholds. "
        "The replicate has no value, is not included in the mean, and is recorded as a warning. NC does not mean absence of activity.</li></ul>",
        "<p>各ウェルの <i>C</i><sub>corr</sub>（0 化なし）の全時系列で、{points} 点以上の連続区間をすべて最小二乗法で直線回帰する。"
        "<i>R</i>² ≥ {r2:g} かつ傾き &gt; 0 の区間を残し、最長のものを選ぶ（同じ長さなら <i>R</i>² 最大）。</p>"
        "<div class='formula'>Activity<sub>B</sub> = 傾き × 60（{unit}/min）</div>"
        "<p>該当区間がない場合は、全曲線を直線回帰し、傾きが 0 より有意に大きいかを検定する（片側 p、閾値 {alpha:g}）。</p>"
        "<ul><li><b>ND</b>（活性未検出）：p ≥ {alpha:g}。Activity<sub>B</sub> を 0 とし、有効な反復として平均に含める。</li>"
        "<li><b>NC</b>（計算不能）：p &lt; {alpha:g}。有意な正の傾向があるが、R² と点数の閾値を満たす直線区間がない。"
        "この反復は値を持たず、平均に含めず、警告に記録する。NC は活性がないことを意味しない。</li></ul>",
    ),
    "m_6": ("6 汇总与残余活性", "6 Summary and residual activity", "6 集計と残存活性"),
    "m_6_body": (
        "<p>同一条件（酶、浓度及除 <code>{x}</code> 以外的全部实验条件）下，对有效重复求均值 <i>m</i> 与样本标准差 <i>s</i>（n−1）。"
        "ND 重复按 0 计入均值；NC 与被剔除的孔不进入均值。</p>"
        "<div class='formula'><i>R</i> = 100 × <i>m</i> / <i>m</i><sub>ref</sub>；"
        "σ<sub><i>R</i></sub> = (100 / <i>m</i><sub>ref</sub>) · √( <i>s</i>² + (<i>m</i>·<i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>)² )</div>"
        "<p>基准水平为 <code>{x}</code> = {ref:g}（T0）。基准自身的误差为 100 × <i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>。"
        "基准均值不大于 {min_ref:g} 时，回退到 x 升序下第一个均值大于该阈值的水平，输出中标记 <code>reference_fallback</code>，"
        "热图以 † 标注；没有可用基准则记为 NC（残余活性无法计算）。</p>",
        "<p>For each condition (enzyme, concentration and all experimental conditions except <code>{x}</code>), the mean <i>m</i> and the sample standard deviation <i>s</i> (n−1) "
        "of the valid replicates are computed. ND replicates enter the mean as 0; NC replicates and excluded wells do not enter the mean.</p>"
        "<div class='formula'><i>R</i> = 100 × <i>m</i> / <i>m</i><sub>ref</sub>; "
        "σ<sub><i>R</i></sub> = (100 / <i>m</i><sub>ref</sub>) · √( <i>s</i>² + (<i>m</i>·<i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>)² )</div>"
        "<p>The reference level is <code>{x}</code> = {ref:g} (T0). The error of the reference itself is 100 × <i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>. "
        "When the reference mean is not greater than {min_ref:g}, the first level in ascending x whose mean exceeds that threshold is used instead, "
        "<code>reference_fallback</code> is set in the outputs and the heat maps mark it with †. Without a usable reference the residual activity is NC (not computable).</p>",
        "<p>同一条件（酵素、濃度、および <code>{x}</code> 以外のすべての実験条件）ごとに、有効な反復の平均 <i>m</i> と標本標準偏差 <i>s</i>（n−1）を求める。"
        "ND の反復は 0 として平均に含め、NC の反復と除外ウェルは平均に含めない。</p>"
        "<div class='formula'><i>R</i> = 100 × <i>m</i> / <i>m</i><sub>ref</sub>；"
        "σ<sub><i>R</i></sub> = (100 / <i>m</i><sub>ref</sub>) · √( <i>s</i>² + (<i>m</i>·<i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>)² )</div>"
        "<p>基準水準は <code>{x}</code> = {ref:g}（T0）。基準自身の誤差は 100 × <i>s</i><sub>ref</sub> / <i>m</i><sub>ref</sub>。"
        "基準の平均が {min_ref:g} 以下の場合は、x の昇順で平均がこの閾値を超える最初の水準に切り替え、出力に <code>reference_fallback</code> を記録し、"
        "ヒートマップに † を付ける。使える基準がない場合は NC（残存活性を計算不能）とする。</p>",
    ),
    # ---- anomaly section ----
    "a_flagged": (
        "被剔除的孔（异常检测，判据见方法 2）",
        "Excluded wells (anomaly detection; criteria in method 2)",
        "除外されたウェル（異常検出。基準は方法 2 を参照）",
    ),
    "a_warnings": ("警告", "Warnings", "警告"),
    "a_warnings_note": (
        "以下情况不中断程序，仅记录。完整内容见 <code>03_warnings.csv</code>。",
        "The following do not stop the run and are only recorded. The full list is in <code>03_warnings.csv</code>.",
        "以下は実行を中断せず記録のみ行う。全内容は <code>03_warnings.csv</code> を参照。",
    ),
    "a_status": (
        "ND、NC 与被剔除的样品孔",
        "ND, NC and excluded sample wells",
        "ND・NC および除外されたサンプルウェル",
    ),
    "a_status_note": (
        "<b>ND</b>：未检出活性（整条曲线没有显著正向趋势），记为 0 并计入均值。"
        "<b>NC</b>：无法计算（有显著正向趋势但没有合格线性区间），不进入均值。<b>excluded_anomaly</b>：被异常检测剔除。",
        "<b>ND</b>: no activity detected (no significant positive trend over the whole curve); recorded as 0 and counted in the mean. "
        "<b>NC</b>: not computable (significant positive trend but no qualifying linear interval); not included in the mean. "
        "<b>excluded_anomaly</b>: removed by anomaly detection.",
        "<b>ND</b>：活性未検出（全曲線に有意な正の傾向がない）。0 として平均に含める。"
        "<b>NC</b>：計算不能（有意な正の傾向があるが条件を満たす直線区間がない）。平均に含めない。"
        "<b>excluded_anomaly</b>：異常検出により除外。",
    ),
    # ---- result tables ----
    "r_title": (
        "{name}：残余活性（%，均值 ± 误差）",
        "{name}: residual activity (%, mean ± error)",
        "{name}：残存活性（%、平均 ± 誤差）",
    ),
    "r_name_A": ("Method A 累计产物释放量", "Method A accumulated product release", "Method A 累積生成物量"),
    "r_name_B": ("Method B 催化速率", "Method B catalytic rate", "Method B 触媒速度"),
    "r_note": (
        "ND：该条件所有重复均未检出活性（残余活性 0%）。NC：没有有效重复或没有可用基准，无法计算。"
        "†：T0 不可用，已回退到后续水平作为 100% 基准。*：含 ND 重复（按 0 计入）或 NC/被剔除重复（未计入），数量见 05_summary.csv。",
        "ND: all replicates of the condition show no activity (residual activity 0%). NC: no valid replicate or no usable reference; not computable. "
        "†: T0 unusable; a later level is used as the 100% reference. *: contains ND replicates (counted as 0) or NC/excluded replicates (not counted); counts are in 05_summary.csv.",
        "ND：その条件のすべての反復で活性が未検出（残存活性 0%）。NC：有効な反復または使える基準がなく計算不能。"
        "†：T0 が使えず、後続の水準を 100% の基準とした。*：ND の反復（0 として算入）または NC・除外された反復（算入せず）を含む。件数は 05_summary.csv を参照。",
    ),
    "r_nd_cell": ("ND（0）", "ND (0)", "ND（0）"),
    # ---- figures / files ----
    "f_none": (
        "本次运行未生成图（--no-figures）。",
        "No figures were generated in this run (--no-figures).",
        "今回の実行では図を生成していない（--no-figures）。",
    ),
    "f_fit_details": (
        "Figure 2 拟合区间诊断（展开）",
        "Figure 2 Fitted-interval diagnostics (expand)",
        "Figure 2 フィット区間の診断（展開）",
    ),
    "file_cols": ("文件|内容|规模", "File|Content|Size", "ファイル|内容|規模"),
    "file_shape": ("{rows} 行 × {cols} 列", "{rows} rows × {cols} columns", "{rows} 行 × {cols} 列"),
    "file_main_cols": ("主要列", "Main columns", "主な列"),
    "file_col_header": ("列|含义", "Column|Meaning", "列|意味"),
    "file_figure_size": ("PNG + 可编辑 SVG", "PNG + editable SVG", "PNG + 編集可能な SVG"),
    "repro_cols": ("输入|路径|SHA-256", "Input|Path|SHA-256", "入力|パス|SHA-256"),
    "repro_versions": ("软件版本：{versions}", "Software versions: {versions}", "ソフトウェアのバージョン：{versions}"),
    # ---- file docs ----
    "doc_report": (
        "本报告（中文、英文、日文三个版本，内容相同）：处理方法、公式、异常报告、结果摘要与文件清单。",
        "This report (Chinese, English and Japanese versions with identical content): processing methods, formulas, anomaly report, result summary and file list.",
        "本レポート（中国語・英語・日本語の 3 版。内容は同一）：処理方法、数式、異常レポート、結果の要約、ファイル一覧。",
    ),
    "doc_01": (
        "全部读数的逐点处理记录。每行一个读数，保留从原始信号到 blank 校正后浓度的全部中间量，用于追溯。",
        "Point-by-point processing record of all readings. One row per reading, keeping every intermediate quantity from the raw signal to the blank-corrected concentration for traceability.",
        "全測定値の点ごとの処理記録。1 行が 1 測定値で、生シグナルから blank 補正後の濃度までの中間量をすべて保持し、追跡に用いる。",
    ),
    "doc_01_c1": (
        "输入读数及其时间、原始信号",
        "Input reading with its time and raw signal",
        "入力された測定値、その時刻と生シグナル",
    ),
    "doc_01_c2": (
        "相对该孔第一个读数的时间（s）",
        "Time relative to the first reading of the well (s)",
        "そのウェルの最初の測定値からの時間（s）",
    ),
    "doc_01_c3": (
        "来自 layout 的孔信息与实验条件",
        "Well information and experimental conditions from the layout",
        "layout 由来のウェル情報と実験条件",
    ),
    "doc_01_c4": (
        "该孔是否被异常检测剔除",
        "Whether the well was excluded by anomaly detection",
        "そのウェルが異常検出で除外されたか",
    ),
    "doc_01_c5": (
        "由标准曲线换算的浓度（报告单位），未做 blank 校正",
        "Concentration converted by the standard curve (report unit), without blank correction",
        "検量線で換算した濃度（レポート単位）。blank 補正前",
    ),
    "doc_01_c6": (
        "该读数时间处 blank 均值、SD 与参与均值的 blank 孔数",
        "Blank mean and SD at the reading time, and the number of blank wells in the mean",
        "その測定時刻の blank 平均・SD と、平均に使った blank ウェル数",
    ),
    "doc_01_c7": (
        "该读数时间是否晚于 blank 最后读数时间（此时 blank 取端点值）",
        "Whether the reading time is later than the last blank reading (the blank endpoint value is used then)",
        "測定時刻が blank の最後の測定より後か（その場合は blank の端点値を使用）",
    ),
    "doc_01_c8": (
        "blank 校正后的浓度 = conc_raw − blank_mean，保留负值",
        "Blank-corrected concentration = conc_raw − blank_mean, negative values kept",
        "blank 補正後の濃度 = conc_raw − blank_mean。負値は保持",
    ),
    "doc_01_c9": (
        "负值归零后的浓度 = max(conc_corrected, 0)，仅用于 Method A",
        "Concentration after clipping negatives = max(conc_corrected, 0), used only by Method A",
        "負値を 0 にした濃度 = max(conc_corrected, 0)。Method A のみで使用",
    ),
    "doc_02": (
        "逐孔异常检测结果（样品孔与 blank 孔），无论是否被剔除均列出检测统计量。",
        "Per-well anomaly detection results (sample and blank wells); the detection statistics are listed whether or not the well was excluded.",
        "ウェルごとの異常検出結果（サンプルと blank）。除外の有無にかかわらず検出統計量を記載する。",
    ),
    "doc_02_c1": ("检测窗口内的读数点数", "Number of readings in the detection window", "検出ウィンドウ内の測定点数"),
    "doc_02_c2": (
        "窗口内原始信号线性回归的斜率、R² 与拟合降幅",
        "Slope, R² and fitted drop of the linear regression of the raw signal in the window",
        "ウィンドウ内の生シグナルの直線回帰の傾き、R²、回帰上の低下量",
    ),
    "doc_02_c3": (
        "True 表示该孔被剔除，不参与任何后续计算",
        "True means the well is excluded and takes no part in any later calculation",
        "True はそのウェルが除外され、以降の計算に使われないことを示す",
    ),
    "doc_03": (
        "设计与结果层面的警告（程序不中断）：blank 条件不一致、blank 外推、Method B 的 NC、有效重复不足、基准回退等。",
        "Warnings on design and results (the run continues): blank condition mismatch, blank extrapolation, Method B NC, too few valid replicates, reference fallback, etc.",
        "設計と結果に関する警告（実行は中断しない）：blank 条件の不一致、blank の外挿、Method B の NC、有効な反復の不足、基準の切り替えなど。",
    ),
    "doc_03_c1": ("警告类别", "Warning category", "警告の種類"),
    "doc_03_c2": (
        "涉及的孔、blank 组或条件",
        "Well, blank group or condition concerned",
        "対象のウェル、blank グループ、または条件",
    ),
    "doc_03_c3": (
        "说明（message_zh / message_en / message_ja 三列）",
        "Description (columns message_zh / message_en / message_ja)",
        "説明（message_zh / message_en / message_ja の 3 列）",
    ),
    "doc_04": (
        "重复（孔）级计算结果与拟合参数。每个样品孔一行。",
        "Replicate (well) level results and fit parameters. One row per sample well.",
        "反復（ウェル）単位の計算結果とフィットパラメータ。サンプルウェルごとに 1 行。",
    ),
    "doc_04_c1": (
        "Method A 累计产物释放量（报告单位），已做零值处理",
        "Method A accumulated product release (report unit), truncated at 0",
        "Method A の累積生成物量（レポート単位）。0 で打ち切り済み",
    ),
    "doc_04_c2": (
        "Method A 零值处理前的数值",
        "Method A value before truncation at 0",
        "Method A の 0 で打ち切る前の値",
    ),
    "doc_04_c3": (
        "Method A 不做浓度归零的对照结果",
        "Method A control result without clipping negative concentrations",
        "Method A で負濃度を 0 にしない対照結果",
    ),
    "doc_04_c4": (
        "窗口起始/末尾 k 点的归零后均值",
        "Mean of the first/last k points of the window after clipping",
        "ウィンドウ先頭・末尾 k 点の 0 化後の平均",
    ),
    "doc_04_c5": (
        "Method B 催化速率（报告单位/min）",
        "Method B catalytic rate (report unit/min)",
        "Method B の触媒速度（レポート単位/min）",
    ),
    "doc_04_c6": (
        "Method B 选定区间的拟合截距、R²、点数",
        "Intercept, R² and number of points of the interval selected by Method B",
        "Method B で選ばれた区間の切片、R²、点数",
    ),
    "doc_04_c7": (
        "整条曲线线性趋势的斜率与单侧 p 值，用于区分 ND 与 NC",
        "Slope and one-sided p of the linear trend of the whole curve, used to separate ND from NC",
        "全曲線の直線トレンドの傾きと片側 p 値。ND と NC の区別に用いる",
    ),
    "doc_04_c8": (
        "Method B 选定区间的起止时间（s）",
        "Start and end time (s) of the interval selected by Method B",
        "Method B で選ばれた区間の開始・終了時刻（s）",
    ),
    "doc_04_c9": ("OK / excluded_anomaly", "OK / excluded_anomaly", "OK / excluded_anomaly"),
    "doc_04_c10": (
        "OK / ND（未检出活性，activity_B 记 0）/ NC_no_linear_interval（无法计算，activity_B 为空）/ excluded_anomaly",
        "OK / ND (no activity detected, activity_B set to 0) / NC_no_linear_interval (not computable, activity_B empty) / excluded_anomaly",
        "OK / ND（活性未検出、activity_B は 0）/ NC_no_linear_interval（計算不能、activity_B は空）/ excluded_anomaly",
    ),
    "doc_05": (
        "按实验条件与 x 因素汇总的重复统计。activity 取 A、A_noclip、B。",
        "Replicate statistics summarised by experimental condition and x factor. activity takes A, A_noclip and B.",
        "実験条件と x 因子ごとの反復統計。activity は A、A_noclip、B。",
    ),
    "doc_05_c1": (
        "进入均值的重复数（含记为 0 的 ND 重复）",
        "Number of replicates in the mean (including ND replicates recorded as 0)",
        "平均に含めた反復数（0 として算入した ND を含む）",
    ),
    "doc_05_c2": (
        "该条件下 ND、NC、被剔除的重复数",
        "Number of ND, NC and excluded replicates in the condition",
        "その条件の ND、NC、除外された反復数",
    ),
    "doc_05_c3": (
        "均值与样本标准差（ddof=1）",
        "Mean and sample standard deviation (ddof=1)",
        "平均と標本標準偏差（ddof=1）",
    ),
    "doc_06": (
        "残余活性：各条件相对基准水平（默认预孵育 0 h）的百分比及误差。",
        "Residual activity: percentage of each condition relative to the reference level (default pre-incubation 0 h) and its error.",
        "残存活性：各条件の基準水準（既定は前培養 0 h）に対する百分率と誤差。",
    ),
    "doc_06_c1": ("残余活性（%）及其误差", "Residual activity (%) and its error", "残存活性（%）とその誤差"),
    "doc_06_c2": (
        "100% 基准所在的 x 值与基准活性均值",
        "x value of the 100% reference and the mean reference activity",
        "100% 基準の x 値と基準活性の平均",
    ),
    "doc_06_c3": (
        "True 表示 T0 不可用，已回退到后续水平作为基准",
        "True means T0 is unusable and a later level was used as the reference",
        "True は T0 が使えず、後続の水準を基準にしたことを示す",
    ),
    "doc_06_c4": (
        "OK / ND（所有重复均未检出活性，残余活性 0%）/ NC（没有有效重复）/ NC_no_reference（没有可用基准）",
        "OK / ND (no activity in any replicate, residual activity 0%) / NC (no valid replicate) / NC_no_reference (no usable reference)",
        "OK / ND（全反復で活性未検出、残存活性 0%）/ NC（有効な反復なし）/ NC_no_reference（使える基準なし）",
    ),
    "doc_run_info": (
        "复现信息：输入文件路径与 SHA-256、完整配置文本、软件版本。",
        "Reproducibility information: input file paths and SHA-256, full configuration text, software versions.",
        "再現情報：入力ファイルのパスと SHA-256、設定ファイル全文、ソフトウェアのバージョン。",
    ),
    "doc_fig1": (
        "Figure 1 反应动力学曲线：blank 校正后的浓度随 reader 时间变化，颜色表示 x 因素，按酶与条件分面；灰色虚线为被剔除孔。",
        "Figure 1 Reaction kinetics: blank-corrected concentration against reader time, colour for the x factor, faceted by enzyme and condition; gray dashed lines are excluded wells.",
        "Figure 1 反応速度曲線：blank 補正後の濃度とリーダー時間の関係。色は x 因子、酵素と条件ごとに分割。灰色の破線は除外ウェル。",
    ),
    "doc_fig2": (
        "Figure 2 拟合区间诊断：每个条件一个文件，实线为实测曲线，虚线为 Method B 选定的线性区间，标注斜率、R²、点数。",
        "Figure 2 Fitted-interval diagnostics: one file per condition; solid line is the measured curve, dashed line the linear interval selected by Method B, annotated with slope, R² and point count.",
        "Figure 2 フィット区間の診断：条件ごとに 1 ファイル。実線は実測曲線、破線は Method B が選んだ直線区間で、傾き・R²・点数を表示。",
    ),
    "doc_fig3": (
        "Figure 3 累计产物释放量随 x 因素变化（mean ± SD，灰点为各重复），Y 轴从 0 开始，同一种酶的分面共用 Y 轴。",
        "Figure 3 Accumulated product release against the x factor (mean ± SD, gray dots are replicates); Y axis starts at 0 and is shared by the panels of one enzyme.",
        "Figure 3 累積生成物量と x 因子の関係（平均 ± SD、灰色の点は各反復）。Y 軸は 0 から始まり、同一酵素のパネルで共通。",
    ),
    "doc_fig4": (
        "Figure 4 催化速率随 x 因素变化（mean ± SD），其余同 Figure 3。",
        "Figure 4 Catalytic rate against the x factor (mean ± SD); otherwise as Figure 3.",
        "Figure 4 触媒速度と x 因子の関係（平均 ± SD）。その他は Figure 3 と同じ。",
    ),
    "doc_fig5": (
        "Figure 5 累计产物释放量的残余活性热图，格内为残余活性及误差，左侧为基准处绝对活性。",
        "Figure 5 Heat map of residual activity of the accumulated product release; cells show residual activity and error, the left column the absolute activity at the reference.",
        "Figure 5 累積生成物量の残存活性ヒートマップ。セルに残存活性と誤差、左の列に基準での絶対活性を表示。",
    ),
    "doc_fig6": (
        "Figure 6 催化速率的残余活性热图，布局与色标同 Figure 5。",
        "Figure 6 Heat map of residual activity of the catalytic rate; layout and colour scale as Figure 5.",
        "Figure 6 触媒速度の残存活性ヒートマップ。レイアウトとカラースケールは Figure 5 と同じ。",
    ),
    # ---- legends ----
    "l_end": ("。", ". ", "。"),
    "l_semicolon": ("；", "; ", "；"),
    "l_list": ("、", ", ", "、"),
    "l_def_nd": (
        "<b>ND</b>（未检出活性）：整条曲线斜率的单侧趋势检验 p ≥ {alpha:g}，activity 记为 0 并计入均值。",
        "<b>ND</b> (no activity detected): one-sided trend test of the whole-curve slope gives p ≥ {alpha:g}; activity is recorded as 0 and counted in the mean.",
        "<b>ND</b>（活性未検出）：全曲線の傾きの片側トレンド検定で p ≥ {alpha:g}。activity は 0 とし、平均に含める。",
    ),
    "l_def_nc": (
        "<b>NC</b>（无法计算）：整条曲线有显著正向趋势，但没有 ≥ {points} 点且 R² ≥ {r2:g} 的线性区间，该重复不进入均值，不表示没有活性。",
        "<b>NC</b> (not computable): the whole curve has a significant positive trend but no linear interval with ≥ {points} points and R² ≥ {r2:g}; the replicate is not included in the mean and does not indicate absence of activity.",
        "<b>NC</b>（計算不能）：全曲線に有意な正の傾向があるが、{points} 点以上かつ R² ≥ {r2:g} の直線区間がない。この反復は平均に含めず、活性がないことを意味しない。",
    ),
    "l_def_excl": (
        "<b>excluded</b>：被异常检测剔除（窗口内信号持续下降），不参与任何计算。",
        "<b>excluded</b>: removed by anomaly detection (signal keeps decreasing in the window); takes no part in any calculation.",
        "<b>excluded</b>：異常検出により除外（ウィンドウ内でシグナルが下降し続ける）。いかなる計算にも使用しない。",
    ),
    "l_fig1": (
        "<b>Figure 1　反应动力学曲线。</b>横轴：reader 时间（min，自各孔第一个读数起算）；纵轴：blank 校正后的浓度（{unit}，保留负值，未归零）。"
        "每条线为一个样品孔，共 {wells} 孔、{groups} 个条件组，每个子图对应一个条件组。颜色表示 <code>{x}</code>（{levels}）。"
        "水平灰色虚线为浓度 0 的基线。灰色虚线与 × 为被异常检测剔除的孔（{excluded} 个，判据见方法 2）。blank 校正见方法 3。",
        "<b>Figure 1. Reaction kinetics.</b> x axis: reader time (min, from the first reading of each well); y axis: blank-corrected concentration ({unit}, negative values kept, not clipped). "
        "Each line is one sample well, {wells} wells in {groups} condition groups, one panel per condition group. Colour indicates <code>{x}</code> ({levels}). "
        "The horizontal gray dashed line is the zero-concentration baseline. Gray dashed lines and × mark wells excluded by anomaly detection ({excluded} wells; criteria in method 2). Blank correction: method 3.",
        "<b>Figure 1　反応速度曲線。</b>横軸：リーダー時間（min、各ウェルの最初の測定から）、縦軸：blank 補正後の濃度（{unit}、負値は保持し 0 化しない）。"
        "各線は 1 つのサンプルウェルで、{wells} ウェル・{groups} 条件グループ、パネルは条件グループごと。色は <code>{x}</code>（{levels}）を示す。"
        "水平の灰色破線は濃度 0 の基線。灰色の破線と × は異常検出で除外したウェル（{excluded} 個、基準は方法 2）。blank 補正は方法 3 を参照。",
    ),
    "l_fig2": (
        "<b>Figure 2　拟合区间诊断：{label}。</b>每行对应一个 <code>{x}</code> 水平，每个子图为一个重复孔。黑色实线与圆点：blank 校正后的实测曲线；"
        "红色虚线：Method B 选定的线性区间（至少 {points} 点、R² ≥ {r2:g}、斜率为正，取最长者）。子图内标注斜率、R² 与区间点数。"
        "本组 {n} 孔：OK {ok}、ND {nd}、NC {nc}、被剔除 {excl}。",
        "<b>Figure 2. Fitted-interval diagnostics: {label}.</b> Each row is one level of <code>{x}</code>, each panel one replicate well. Black line and dots: blank-corrected measured curve; "
        "red dashed line: linear interval selected by Method B (at least {points} points, R² ≥ {r2:g}, positive slope, longest chosen). Each panel gives slope, R² and number of points. "
        "This group has {n} wells: OK {ok}, ND {nd}, NC {nc}, excluded {excl}.",
        "<b>Figure 2　フィット区間の診断：{label}。</b>各行は <code>{x}</code> の 1 水準、各パネルは 1 つの反復ウェル。黒の実線と点：blank 補正後の実測曲線。"
        "赤の破線：Method B が選んだ直線区間（{points} 点以上、R² ≥ {r2:g}、傾きが正、最長のもの）。各パネルに傾き・R²・区間の点数を表示。"
        "このグループは {n} ウェル：OK {ok}、ND {nd}、NC {nc}、除外 {excl}。",
    ),
    "l_common": (
        "每个子图为一个条件组（共 {groups} 个），蓝色点线为各重复的均值，误差棒为样本标准差（n−1），灰色点为各重复；"
        "进入均值的重复数 n = {n_min}–{n_max}。同一种酶的子图共用 Y 轴，Y 轴从 0 开始。",
        "Each panel is one condition group ({groups} in total); the blue line with dots is the mean of the replicates, error bars are the sample standard deviation (n−1), gray dots are the replicates; "
        "the number of replicates in the mean is n = {n_min}–{n_max}. Panels of the same enzyme share the Y axis, which starts at 0.",
        "各パネルは 1 つの条件グループ（計 {groups}）。青の点線は各反復の平均、誤差バーは標本標準偏差（n−1）、灰色の点は各反復。"
        "平均に含めた反復数は n = {n_min}–{n_max}。同一酵素のパネルは Y 軸を共有し、Y 軸は 0 から始まる。",
    ),
    "l_fig3": (
        "<b>Figure 3　累计产物释放量：{enzyme}。</b>横轴：<code>{x}</code>；纵轴：窗口 0–{window:g} s 内的净产物释放量 <i>P</i>（{unit}）"
        "= 末尾 {k} 点均值 − 起始 {k} 点均值，负浓度先归零，<i>P</i> ≤ 0 记为 0。{common}被剔除的孔 {excluded} 个。",
        "<b>Figure 3. Accumulated product release: {enzyme}.</b> x axis: <code>{x}</code>; y axis: net product release <i>P</i> ({unit}) in the window 0–{window:g} s "
        "= mean of the last {k} points − mean of the first {k} points; negative concentrations are set to 0 first, and <i>P</i> ≤ 0 is recorded as 0. {common} Excluded wells: {excluded}.",
        "<b>Figure 3　累積生成物量：{enzyme}。</b>横軸：<code>{x}</code>、縦軸：ウィンドウ 0–{window:g} s の正味の生成物量 <i>P</i>（{unit}）"
        "= 末尾 {k} 点の平均 − 先頭 {k} 点の平均。負濃度は先に 0 とし、<i>P</i> ≤ 0 は 0 と記録する。{common}除外されたウェル：{excluded}。",
    ),
    "l_mark_nd": (
        "空心圆（位于 0）：ND 重复 {n} 个",
        "open circle (at 0): {n} ND replicates",
        "白抜きの丸（0 の位置）：ND の反復 {n} 個",
    ),
    "l_mark_nc": (
        "红色 ×（位于基线，无数值）：NC 重复 {n} 个",
        "red × (on the baseline, no value): {n} NC replicates",
        "赤の ×（基線上、値なし）：NC の反復 {n} 個",
    ),
    "l_fig4": (
        "<b>Figure 4　催化速率：{enzyme}。</b>横轴：<code>{x}</code>；纵轴：Method B 线性区间斜率（{unit}/min）。{common}{marks}{defs}",
        "<b>Figure 4. Catalytic rate: {enzyme}.</b> x axis: <code>{x}</code>; y axis: slope of the Method B linear interval ({unit}/min). {common} {marks}{defs}",
        "<b>Figure 4　触媒速度：{enzyme}。</b>横軸：<code>{x}</code>、縦軸：Method B の直線区間の傾き（{unit}/min）。{common}{marks}{defs}",
    ),
    "l_heat_name_A": ("累计产物释放量", "accumulated product release", "累積生成物量"),
    "l_heat_name_B": ("催化速率", "catalytic rate", "触媒速度"),
    "l_heat": (
        "<b>Figure {number}　{name}的残余活性热图。</b>每行为一个条件组，每列为 <code>{x}</code> 的一个水平。"
        "格内大字为残余活性（%）= 100 × 均值 / 基准均值，下方小字为误差（重复样本 SD 的一阶传播，基准格仅含自身 SD）；"
        "色标 {range}，超出上限按最深色显示。基准水平为 {x} = {ref:g}（T0）。"
        "左侧一列标注实际作为基准的水平及其绝对活性均值（{unit_label}），例如 T0 = 数值；回退时显示所用水平，如 T0.5 = 数值。",
        "<b>Figure {number}. Heat map of residual activity of the {name}.</b> Each row is one condition group, each column one level of <code>{x}</code>. "
        "The large number in a cell is the residual activity (%) = 100 × mean / reference mean; the small number below is the error (first-order propagation of the replicate SD; the reference cell contains only its own SD). "
        "Colour scale {range}; values above the upper limit take the darkest colour. The reference level is {x} = {ref:g} (T0). "
        "The left column gives the level actually used as the reference and its mean absolute activity ({unit_label}), e.g. T0 = value; on fallback the level used is shown, e.g. T0.5 = value.",
        "<b>Figure {number}　{name}の残存活性ヒートマップ。</b>各行は 1 つの条件グループ、各列は <code>{x}</code> の 1 水準。"
        "セル内の大きな数字は残存活性（%）= 100 × 平均 / 基準の平均、下の小さな数字は誤差（反復 SD の一次伝播。基準セルは自身の SD のみ）。"
        "カラースケールは {range}、上限を超える値は最も濃い色で表示。基準水準は {x} = {ref:g}（T0）。"
        "左の列に実際に基準とした水準とその絶対活性の平均（{unit_label}）を表示する（例：T0 = 数値。切り替え時は使用した水準、例：T0.5 = 数値）。",
    ),
    "l_heat_fallback": (
        "† 表示 T0 活性不大于 {min_ref:g}，已回退到后续水平作为 100% 基准（{names}）。",
        "† T0 activity is not greater than {min_ref:g}; a later level is used as the 100% reference ({names}).",
        "† T0 の活性が {min_ref:g} 以下のため、後続の水準を 100% の基準とした（{names}）。",
    ),
    "l_heat_fallback_item": ("{label} 以 {x:g} 为基准", "{label}: reference {x:g}", "{label}：基準 {x:g}"),
    "l_heat_nd": (
        "<b>ND</b>（{n} 格）：该条件所有重复均未检出活性，残余活性 0%。",
        "<b>ND</b> ({n} cells): all replicates of the condition show no activity; residual activity 0%.",
        "<b>ND</b>（{n} セル）：その条件のすべての反復で活性が未検出。残存活性 0%。",
    ),
    "l_heat_nc": (
        "<b>NC</b>（{n} 格，灰色）：没有有效重复，无法计算；在基准列中表示没有可用基准。NC 不表示没有活性。",
        "<b>NC</b> ({n} cells, gray): no valid replicate, not computable; in the reference column it means no usable reference. NC does not indicate absence of activity.",
        "<b>NC</b>（{n} セル、灰色）：有効な反復がなく計算不能。基準の列では使える基準がないことを示す。NC は活性がないことを意味しない。",
    ),
    "l_heat_partial": (
        "* （{n} 格）：该条件含 ND 重复（按 0 计入均值）或 NC/被剔除重复（未计入），数量见 05_summary.csv。",
        "* ({n} cells): the condition contains ND replicates (counted as 0 in the mean) or NC/excluded replicates (not counted); counts are in 05_summary.csv.",
        "* （{n} セル）：ND の反復（0 として平均に算入）または NC・除外された反復（算入せず）を含む。件数は 05_summary.csv を参照。",
    ),
    # ---- warnings ----
    "w_blank_mismatch": (
        "blank 与引用它的样品在 {columns} 中存在不同取值，请确认 blank 设计",
        "The blank and the samples referring to it have different values in {columns}; please check the blank design",
        "blank とそれを参照するサンプルで {columns} の値が異なる。blank の設計を確認すること",
    ),
    "w_blank_extrapolated": (
        "{count} 个读数点晚于 blank 的最后读数时间，blank 取端点值",
        "{count} readings are later than the last blank reading; the blank endpoint value is used",
        "{count} 点の測定値が blank の最後の測定時刻より後で、blank は端点値を使用",
    ),
    "w_blank_single": (
        "可用 blank 重复仅 1 个，blank SD 无法计算",
        "Only 1 usable blank replicate; the blank SD cannot be computed",
        "使用可能な blank の反復が 1 つのみで、blank の SD を計算できない",
    ),
    "w_nc": (
        "{count}/{total} 个重复无法计算（NC）：整条曲线有显著正向趋势，但没有满足 R² 与点数阈值的线性区间，这些重复不进入均值；这不表示没有活性",
        "{count}/{total} replicates not computable (NC): the whole curve has a significant positive trend but no linear interval meets the R² and point-count thresholds; these replicates are not included in the mean; this does not mean absence of activity",
        "{count}/{total} 個の反復が計算不能（NC）：全曲線に有意な正の傾向があるが、R² と点数の閾値を満たす直線区間がない。これらの反復は平均に含めない。活性がないことを意味しない",
    ),
    "w_low_n": (
        "有效重复 n={n}，SD 无法计算",
        "Valid replicates n={n}; the SD cannot be computed",
        "有効な反復 n={n}。SD を計算できない",
    ),
    "w_ref_all_nd": (
        "所有水平均未检出活性（ND），残余活性无法定义，残余活性无法计算（NC）",
        "No activity detected (ND) at any level; residual activity is undefined and not computable (NC)",
        "すべての水準で活性が未検出（ND）。残存活性を定義できず計算不能（NC）",
    ),
    "w_ref_none": (
        "没有均值大于阈值的基准水平，残余活性无法计算（NC）",
        "No reference level with a mean above the threshold; residual activity is not computable (NC)",
        "平均が閾値を超える基準水準がなく、残存活性を計算不能（NC）",
    ),
    "w_ref_fallback": (
        "T0 均值不大于阈值，以 x={x:g} 作为 100% 基准",
        "The T0 mean is not greater than the threshold; x={x:g} is used as the 100% reference",
        "T0 の平均が閾値以下のため、x={x:g} を 100% の基準とした",
    ),
}


def tr(lang, key, **params):
    return TEXTS[key][LANGUAGES.index(lang)].format(**params)


def pair(lang, key):
    return tr(lang, key).split("|")


def warning_row(category, subject, key, **params):
    row = {"category": category, "subject": subject}
    for lang in LANGUAGES:
        row[f"message_{lang}"] = tr(lang, key, **params)
    return row
