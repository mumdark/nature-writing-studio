# nature-writing-studio v2.0.2

**简体中文（当前）** · [English](README_EN.md)

> Nature 风格学术写作 Skill：基于Nature级别正刊文章蒸馏知识库，把任意科学文本（中文或英文草稿）改写成顶刊风格的英文。

## 一键装机

在 Codex 里说

```powershell
请安装本地目录 /path/to/nature-writing-studio-main 中的技能，以该目录的 SKILL.md 为入口。
```

将示例路径换成这份 v2.0.2 的本地路径。GitHub 上游提供写作资源，不是这份本地三接口安装包。包含 **13 个 TSV 知识库和 10 个写作 prompt**。

## 目录结构

```
nature-writing-studio/
├── SKILL.md           <- 技能入口；仓库根目录即 skill 根目录
├── agents/openai.yaml <- 界面信息、调用策略与本地校验清单
├── references/
│   ├── prompts/       <- 写作总则、风格指南与章节 prompt
│   ├── knowledge/     <- 13 个 TSV 知识库及来源记录
│   ├── skill-config.yaml  <- Agent 使用说明、输入和写作约束
│   ├── upstream-sync.md
│   ├── roadmap-v3.md
│   └── changelog.md
├── scripts/           <- 本地 sanity 校验与维护依赖检查
├── requirements.txt   <- 可选的 Python 维护依赖
├── tests/             <- 维护依赖测试及写作样例
│   └── fixtures/zh_splicing.txt
├── README.md          <- 本文件（GitHub 主页）
├── README_EN.md
└── .gitignore
```

所有写作资源路径都相对于技能根目录。`agents/openai.yaml` 保存界面信息、调用策略、本地校验所需的资源清单和 TSV 行数；`references/skill-config.yaml` 保存 Agent 使用说明、输入和写作约束。

## macOS/Linux 和 Windows 本地校验依赖（可选）

写作和由 Agent 执行的上游同步不需要 `PyYAML`。只有运行本地资源校验工具时需要安装它。建议在 skill 根目录创建独立虚拟环境。

```bash
cd /path/to/nature-writing-studio
python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
```

Apple Silicon、Intel Mac 和 Linux 使用相同命令。如果已经激活了虚拟环境，也可以直接运行 `python -m pip install PyYAML`。Windows 请在 PowerShell 中运行：

```powershell
cd C:\path\to\nature-writing-studio
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

缺少依赖时，`scripts/run_e2e_sanity.py` 会打印对应系统的安装提示并停止。正常写作及 Markdown 回复由 Agent 直接完成，不需要额外的渲染脚本。

## 本地校验

安装依赖后，在 macOS/Linux 的仓库根目录运行：

```bash
./.venv/bin/python scripts/run_e2e_sanity.py validate
./.venv/bin/python scripts/run_e2e_sanity.py inspect tests/fixtures/zh_splicing.txt
./.venv/bin/python scripts/run_e2e_sanity.py probe
./.venv/bin/python -m unittest discover -s tests
```

Windows PowerShell 使用：

```powershell
.\.venv\Scripts\python.exe scripts/run_e2e_sanity.py validate
.\.venv\Scripts\python.exe scripts/run_e2e_sanity.py inspect tests/fixtures/zh_splicing.txt
.\.venv\Scripts\python.exe scripts/run_e2e_sanity.py probe
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

`validate` 按 `agents/openai.yaml` 检查技能路由、全部 8 个章节入口、资源文件和 13 个 TSV 的行数。校验器不会把 `SKILL.md` frontmatter 或 `references/skill-config.yaml` 当作 YAML 解析。`inspect` 展示样例对应的候选知识库；`probe` 预览 v3 知识库。

## 自动检查上游

采用与 `nature-plot-studio` 相同的 Agent 按文档执行方式：每次写作请求开始、规划和加载写作资源之前，Agent 按 [upstream-sync.md](references/upstream-sync.md) 检查 GitHub `main` 的 commit，复用完整缓存或下载该 commit 的快照，核对技能名称、版本和写作资源后使用。整次请求或批次只检查一次，并使用同一套资源。

快照按 commit 保存在用户可写临时目录的 `nature-writing-studio-upstream` 缓存中，用 `current.json` 记录活动版本。查询、下载、资源检查或缓存写入失败时，先使用上一次完整的活动快照，不可用时使用内置资源。明确要求离线时跳过联网；指定版本或本地快照时按指定资源执行，指定资源不可用则明确报告。

Agent 可接受当前的 `references/prompts`、`references/knowledge` 布局，也可接受原版 v2.0.1 的 `prompts`、`knowledge` 布局；不要求上游提供当前的 `references/skill-config.yaml`。更新流程不依赖固定同步脚本或 PyYAML，不覆盖安装目录，也不运行后台更新服务。选中的快照提供写作规则、知识库和原版输出模板，已安装版本继续控制 `text / text_compact / full` 三种 Markdown 输出接口。

## Codex 调用示例




```markdown
提示词：
$nature-writing-studio 把下面这句话改写为英文：我们用 CRISPRi 筛选了 287 个转录因子，找到 ZNF219 这个之前没报道过的转录因子，它抑制神经分化。
```



默认只返回 `text` 正文。通过 `output=text|text_compact|full` 选择返回内容：

| 字段 | 含义 | 何时用 |
|---|---|---|
| `text` | 以 `## text` 标题返回正文（Nature 风格英文） | 默认；直接用于投稿 / 润色稿 |
| `text_compact` | 以 `## text_compact` 标题返回紧凑版（约 60–70% 长度） | 投稿字数限制 / 快速预览 |
| `full` | 原样返回所选写作资源的完整输出，包括其摘要和附加字段 | 需要完整结果或审计信息 |

例如：`$nature-writing-studio output=text_compact 请精简下面这段结果……`。单节和多节都只在最外层选择一次输出。`summary` 不是独立接口。`full` 保留原版各目标自己的输出模板，不强制区块数量、摘要格式或字段顺序。明确要求 JSON 或文件时，沿用原版相应格式。

示例如下：

<img width="582" height="577" alt="image" src="https://github.com/user-attachments/assets/113e5887-4f3c-4abe-8b8f-79ea7d7c182d" />



## 核心设计与功能

skill 具有四大核心设计，具体如下：


### ① 真实 Nature 文章蒸馏

不做 LLM 自由发挥，而是从 Nature 正刊文章中按节抽取真实的写作模式，再按节级上下文挑出最匹配的句式。具体抓五类信号：

- **节首 3-gram**（10488 种）—— 比如 abstract 节首最高频是 `here we`（279 篇论文中出现）。
- **节内转折模板**（1668 种）—— 比如 introduction 中 `Although X, Y.` 出现 15 篇 / 15 篇。
- **动词按证据强度分档**（124 种）—— 比如 causal（强）→ `show` / `demonstrate` / `identify`；associative（中）→ `suggest` / `indicate` / `support`；speculative（弱）→ `may` / `could` / `possibly`。
- **跨节衔接模板**（1766 种）—— 比如 intro → results 的 `Having established X, we next asked whether Y`（50 论文）。
- **results 段开头句**（4864 种）—— 比如 `To characterize X, we performed Y`。

合计 19,378 种写作模式。

### ② 逻辑线提炼

基于 input 的可识别结构（方法 + 发现 + 意义）映射出来的写作逻辑（logic_line），并且显式输出到summary中。

**比如上面的输入例子**：我们用 CRISPRi 筛选了 287 个转录因子，找到 ZNF219 这个之前没报道过的转录因子，它抑制神经分化。

**输出 text 是**："Here we applied CRISPRi screening to a panel of 287 transcription factors (TFs) and identified ZNF219, a previously uncharacterized TF, as a repressor of neural differentiation."

**对应的 logic_line 输出是**："screen → single hit → mechanism"


### ③ 分模块写作 + agent 自动识别

skill 不是一锅端改全文，而是按论文模块独立改写（自动识别）。另外提供 `multi_section` 模式，agent 会**自动**根据 input 的内容改写完整多端文章：

| 模块 | 用途 | 输入长度建议 |
|---|---|---|
| `abstract` | 摘要改写 | 100–250 字 |
| `introduction` | 引言改写 | 300–800 字 |
| `methods` | 方法改写 | 200–500 字 |
| `results` | 结果改写 | 300–800 字 |
| `discussion` | 讨论改写 | 300–600 字 |
| `figure_legend` | 图注改写 | 50–150 字 |
| `sentence` | 句级打磨（最短输入） | 任意 |
| `multi_section` | 多个段落内容 | 任意 |

multi_section 模式下输入一篇 800 字的中文草稿，agent 自动识别到这是"results + discussion"类型，套用 SP005 版式（results + discussion 串写），不会硬塞 abstract。


### ④ 基于对抗学习避免 AI 用词

LLM 在模仿 Nature 风格时总会带一些"AI 味"短语。我们基于 30 篇真实文章的内容逻辑，让 LLM 进行重新写作。根据真实文章的内容作为阴性对照，从 LLM 写作的文章中抽出了 136 条 AI-tell（AI常用用词），skill 改写时**永远禁用**。分三级：

| 等级 | 数量 | 典型例子 |
|---|---|---|
| **严重 AI-tell**（必须替换） | 40 | `delve into` / `navigate the complexities of` / `shed light on` / `key role in` |
| **替换词 AI-tell**（优先换回基础词） | 127 | `leverage` / `utilize` / `robust` / `comprehensive` |
| **轻微 AI-tell**（润色掉即可） | 124 | `It's worth noting that` / `Importantly` / `It is important to note` |

执行机制在 [验收层](#验收层verification-layer)——不是软规则。


## 调用方式

两种调用模式，可以按需求选，也可以由agent自动识别模式：

**单节改写（single_section）**：从 7 个 `target` 中选一个，传入对应章节草稿；支持三种输出接口，默认仅返回 `text`。

**整稿编排（multi_section）**：编排器先返回未拼接的 `sections[] + meta`，外层 Agent 按原版规则处理衔接、跳过空缺章节并按顺序拼接两版正文。选择 `full` 时，逐节摘要、实体登记、跨节审计、降级标记等随原版结果保留，`## meta` 可以独立展示。

7 个 single_section 接口共享同一 prompt 模板 `references/prompts/sections/<target>.txt`；multi_section 走独立的编排器 `references/prompts/sections/multi_section.txt`。两种模式都支持 `output=text|text_compact|full`，默认只返回 `text`。

## 蒸馏产物介绍



### 句式 / 衔接类

| TSV | 一句话 | 例子 |
|---|---|---|
| `opener_distribution.tsv`（10488 行） | 节首 3-gram 用什么开头 | abstract：`here we`（387 hits / 279 论文） |
| `gap_transitions.tsv`（1668 行） | 节内转折用什么 pivot | introduction：`Although X, Y.`（15 hits / 15 论文） |
| `cross_section_linkers.tsv`（1766 行） | 跨节衔接模板 | intro → results：`Having established X, we next asked whether Y`（50 论文） |
| `hedge_verbs.tsv`（124 行） | 动词按证据强度分档 | associative 档：`suggest`（1645 hits / 409 论文） |
| `results_discussion_openers.tsv`（4864 行） | results / discussion 段开头句模板 | results：`To characterize X, we performed Y.`（21 hits / 12 论文） |

### 论文结构 / 规则类

| TSV | 一句话 | 例子 |
|---|---|---|
| `paper_story_patterns.tsv`（12 行） | 整篇论文的章节版式 | SP001：abstract → introduction → results → discussion → methods（默认） |
| `cross_section_rules.tsv`（10 行） | 多节编排时的跨节一致性规则 | X001：hedge 不能由弱变强；abstract 用 causal，discussion 不能升级回 causal |
| `inter_section_argue_chains.tsv`（21 行，v3.1 proto） | 3 步论证链（claim → evidence → hedge） | 实验型 paragraph：claim_verb=`show` → evidence_verb=`identify` → hedge_verb=`suggest` |

### 写作规则 / 短语类

| TSV | 一句话 | 例子 |
|---|---|---|
| `writing_rules.tsv`（85 行） | Nature 写作规则编号集 | R001：主动语态；R023：数字 ≥ 10 用阿拉伯、1–9 拼写 |
| `phrase_bank.tsv`（134 行） | 可复用短语模板 | "Taken together, these findings..." |
| `anti_ai_patterns.tsv`（136 行） | AI-tell 黑名单 | 见上方核心设计 ② |
| `domain_register.tsv`（46 行） | 22 个生物学子领域的 register | genomics 用被动少、CRISPR 类用主动 |
| `sentence_stats_by_domain.tsv`（24 行） | 每个领域的真实句长统计 | genomics 摘要平均 23 词 / 句 |

13 个 TSV 共 19,378 行 pattern。每行都至少有一个 Nature 论文 DOI 作为来源锚点；改写时按节级上下文挑最匹配的句式，不靠 LLM 自由发挥。


## 验收层（Verification Layer）

skill 改写后，输出前会经过一个验收层，agent 对内容进行质检，避免出现捏造信息，**5 条规则顺序固定**：

| 规则 | 作用 | 命中示例 |
|---|---|---|
| **1a 回溯性（HARD）** | output 里的 figure 编号、引用 token、数值、organism / tissue / cell-type 等生物实体必须能在 input 里找到同字面或同义词 | input 没提"Fig. 3"，output 出现 "(Fig. 3)" → 删 |
| **1b 通用知识白名单** | 通用科学常识允许不出现在 input | `alternative splicing` / `transcriptome` / `eukaryotes` 不需回溯 |
| **2 em-dash 零容忍** | output 不允许 U+2014 | "regulation—mediated by..." → 改写 |
| **2.5 em-dash 确定性清洗** | `text` / `text_compact` 各跑一次 `strip_em_dash()`；hard post-process | 同上，强制 |
| **4 引用要求** | introduction 的 background claim 必须带引用 | "Several studies have shown..." 没引用 → 补 [1] / [2] 占位 |

**修复方式**：先删幻觉 token；若整句依赖该 token 就改写该句，其它节段不动。

**白名单**（改写词库内、不需回溯）：
- **连接词**：and / then / here / through / by / using / with / of / from / to / in / on / as / that
- **通用动词**：show / identify / report / use / perform / measure / observe / suggest / demonstrate / establish / find
- **通用名词**：sample / cell / data / figure / method / condition / group / replicate / trial / experiment / analysis
- **领域通用实体**：CRISPR / CRISPRi / TF / RNA / DNA / mRNA / PCR

白名单之外 token 一律需回溯；不能回溯即伪造。

## 🤝 Contributions

欢迎提出问题、建议和提交 Pull Request！

