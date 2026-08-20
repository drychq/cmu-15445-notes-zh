# 翻译与排版规则（处理单份 PDF 的代理必读）

本文件是 `notes/` 英文 PDF → `notes-zh/` 中文 Markdown 流水线的权威规则。与任务提示冲突时以本文件为准。所有路径相对仓库根 `/home/chq/Desktop/bustub-private`。

## 总原则

忠实翻译：不总结、不扩写、不删减、不调换顺序。原文一段对应译文一段，保持章节层级、编号与图文位置对应。读者具备一定英文能力，目标是降低阅读负担而不是彻底汉化，因此要保留英文术语线索。凡是拿不准的内容（提取失真、看不清、语义歧义），宁可裁图保留原样并注明「（原文截图）」，也不要靠猜生成文本。

## 术语

- 关键术语首次出现写作「中文（English）」，之后按语境用中文或通用英文缩写（如 WAL、2PL、MVCC、OCC 直接用缩写）。
- `notes-zh/_meta/GLOSSARY.md` 是权威术语表，动笔前必须通读并全程遵守；同一术语全篇一致。
- 本篇新固定下来且表中没有的术语，记入 `.status.json` 的 `new_terms`；不要直接改 GLOSSARY.md（由主控代理合并）。
- 不翻译：专有名词（BusTub、PostgreSQL、Andy Pavlo 等人名/系统名）、SQL 关键字、论文与书名、文件名、代码标识符、课程编号。

## 各类内容的处理

- 正文、标题、列表、简单表格：提取并翻译。简单表格指无合并单元格、纯文字、列数不多，译成 Markdown 表格（表头与内容一并翻译，术语规则照旧）。
- 代码、SQL、命令、配置、伪代码：代码块用围栏原样保留并标语言（如 ```sql）。代码内注释可译成中文，其余逐字保留；提取文本与 PDF 显示不一致时以 PDF 视觉内容为准逐字转录。行内代码用反引号。
- 公式与符号：行内简单符号直接用字符写出（如 O(n log n)、R ⋈ S、σ、π）；关系代数带下标的记号统一用行内代码加下标花括号，如 `σ_{b_id=102}(R ⋈ S)`、`π_{name}(R)`，不裁图；复杂公式、推导、对齐敏感的数学内容 → 裁图。
- 图示、图表、复杂表格、终端/代码截图、排版复杂区域：从 PDF 裁图嵌入（流程见下节）。图注「Figure N: ...」译为「**图 N**：……」放在图片下一行。图内英文不做处理。
- 页眉、页脚、页码、课程水印行（如 "Fall 2025 – Lecture #04"、"Page 2 of 5"、"15-445/645 Database Systems"）：一律丢弃。
- 脚注：译为行内括号注或 Markdown 脚注 `[^n]`，保持与正文对应。

## 裁图流程

1. prep 脚本已生成（若未生成先运行，命令见任务提示）：`<docdir>/.work/pages/page-NN.png|.txt` 为整页渲染与整页文本；`<docdir>/.work/fig-candidates/pNN-candK.png` 与 `manifest.json` 为自动检测的图形候选区。
2. 选用候选前必须用 Read 查看该 PNG，确认内容完整、无裁多裁漏，再 `cp` 到 `<docdir>/images/`，命名为 `pNN-语义名.png`（如 `p02-page-table.png`）。
3. 候选不合适（裁多、裁漏、缺失）时自定裁剪：先 Read 整页 `page-NN.png` 目测比例，再运行
   `notes-zh/_meta/.venv/bin/python notes-zh/_meta/extract_pdf.py crop <pdf> <页码> x0,y0,x1,y1 <out.png> --frac`
   （坐标为页面宽高的 0~1 比例，原点左上角）。裁完必须 Read 检查，不对就调整重裁。
4. Markdown 中图片一律用相对路径 `images/xxx.png`，且放在与原文相同的位置（对应段落之间）。禁止引用 `.work/` 下的路径。

## Markdown 版式

- H1 一行：讲义类 `# 第 NN 讲：中文标题（English Title）`；论文类 `# 中文标题（English Title）`。
- H1 下加来源行，例如：`> 译自 notes/04-bufferpool.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md`。
- 原文 `1 Introduction` → `## 1 引言（Introduction）`，小节依此类推，保留编号；无编号的加粗小标题 → `### 中文（English）`。
- 保留原文的 **加粗** 与 *斜体* 强调；原文斜体的术语按术语规则处理。
- 中英文之间、中文与数字之间加半角空格；正文标点用中文全角（代码、公式、路径内除外）。

## 落盘与断点

- 逐块翻译：每翻完一块就用 Write 写入 `<docdir>/.work/chunks/chunk-NN.md`（NN 两位数字与页码段对应，按文件名排序拼接后必须是完整文档），不要等全文完成才落盘。
- 全部块完成后执行 `cat <docdir>/.work/chunks/chunk-*.md > <docdir>/<slug>.md`，然后运行
  `notes-zh/_meta/.venv/bin/python notes-zh/_meta/qa_check.py <docdir>` 并修复其报告的问题（未引用图片若确属多裁可不处理，但要在 issues 里说明）。
- 最后写 `<docdir>/.status.json`（UTF-8 JSON）：
  `{"status": "done|failed", "pages": N, "chunks": K, "images_used": M, "new_terms": [{"en": "...", "zh": "..."}], "issues": ["需人工复核的点; 失败时写原因"]}`
- 代理返回文本不超过 12 行：状态、页数、用图数、new_terms、疑点。禁止把译文正文粘贴进返回文本。中途失败时保留已完成的 chunks，写好 `.status.json` 再返回失败原因。
