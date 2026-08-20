# notes-zh：15-445 讲义中文翻译

`notes/` 下英文 PDF 的中文 Markdown 译本。每份一个目录：`<slug>/<slug>.md` 为译文，`images/` 为从原 PDF 裁剪的插图，`<slug>.pdf` 为由 Markdown 生成的中文 PDF（pandoc + xelatex）。术语全库统一，对照表见 [`_meta/GLOSSARY.md`](_meta/GLOSSARY.md)；各篇遗留疑点记录在各自的 `.status.json`（`issues` 字段）。

| 讲次 | 标题 | 译文 |
|---|---|---|
| 01 | 关系模型与关系代数（Relational Model & Algebra） | [md](01-relationalmodel/01-relationalmodel.md) · [pdf](01-relationalmodel/01-relationalmodel.pdf) |
| 02 | 现代 SQL（Modern SQL） | [md](02-modernsql/02-modernsql.md) · [pdf](02-modernsql/02-modernsql.pdf) |
| 03 | 数据库存储·一（Database Storage Part I） | [md](03-storage1/03-storage1.md) · [pdf](03-storage1/03-storage1.pdf) |
| 04 | 内存与磁盘管理（Memory & Disk Management） | [md](04-bufferpool/04-bufferpool.md) · [pdf](04-bufferpool/04-bufferpool.pdf) |
| 05 | 数据库存储·二（Database Storage Part II） | [md](05-storage2/05-storage2.md) · [pdf](05-storage2/05-storage2.pdf) |
| 06 | 存储模型与压缩（Storage Models & Compression） | [md](06-storage3/06-storage3.md) · [pdf](06-storage3/06-storage3.pdf) |
| 07 | 哈希表（Hash Tables） | [md](07-hashtables/07-hashtables.md) · [pdf](07-hashtables/07-hashtables.pdf) |
| 08 | 索引与过滤器 I（Indexes & Filters I） | [md](08-indexes1/08-indexes1.md) · [pdf](08-indexes1/08-indexes1.pdf) |
| 09 | 索引 II（Indexes II） | [md](09-indexes2/09-indexes2.md) · [pdf](09-indexes2/09-indexes2.pdf) |
| 10 | 索引并发控制（Index Concurrency Control） | [md](10-indexconcurrency/10-indexconcurrency.md) · [pdf](10-indexconcurrency/10-indexconcurrency.pdf) |
| 11 | 排序与聚合算法（Sorting & Aggregation Algorithms） | [md](11-sorting/11-sorting.md) · [pdf](11-sorting/11-sorting.pdf) |
| 12 | 连接算法（Joins Algorithms） | [md](12-joins/12-joins.md) · [pdf](12-joins/12-joins.pdf) |
| 13 | 查询处理 I（Query Processing I） | [md](13-queryexecution1/13-queryexecution1.md) · [pdf](13-queryexecution1/13-queryexecution1.pdf) |
| 14 | 查询执行 II（Query Execution II） | [md](14-queryexecution2/14-queryexecution2.md) · [pdf](14-queryexecution2/14-queryexecution2.pdf) |
| 15 | 查询规划与优化（Query Planning & Optimization） | [md](15-optimization1/15-optimization1.md) · [pdf](15-optimization1/15-optimization1.pdf) |
| 16 | 查询规划与优化 II（Query Planning & Optimization II） | [md](16-optimization2/16-optimization2.md) · [pdf](16-optimization2/16-optimization2.pdf) |
| 17 | 并发控制理论（Concurrency Control Theory） | [md](17-concurrencycontrol/17-concurrencycontrol.md) · [pdf](17-concurrencycontrol/17-concurrencycontrol.pdf) |
| 18 | 两阶段锁（Two-Phase Locking） | [md](18-twophaselocking/18-twophaselocking.md) · [pdf](18-twophaselocking/18-twophaselocking.pdf) |
| 19 | 时间戳排序并发控制（Timestamp Ordering CC） | [md](19-timestampordering/19-timestampordering.md) · [pdf](19-timestampordering/19-timestampordering.pdf) |
| 20 | 多版本并发控制（Multi-Version CC） | [md](20-multiversioning/20-multiversioning.md) · [pdf](20-multiversioning/20-multiversioning.pdf) |
| 21 | 数据库日志（Database Logging） | [md](21-logging/21-logging.md) · [pdf](21-logging/21-logging.pdf) |
| 22 | 数据库故障恢复（Database Crash Recovery） | [md](22-recovery/22-recovery.md) · [pdf](22-recovery/22-recovery.pdf) |
| 23 | 分布式数据库导论（Intro to Distributed Databases） | [md](23-distributed1/23-distributed1.md) · [pdf](23-distributed1/23-distributed1.pdf) |
| 24 | 分布式数据库系统 II（Distributed Database Systems II） | [md](24-distributed2/24-distributed2.md) · [pdf](24-distributed2/24-distributed2.pdf) |
| 论文 | ARC：自调优、低开销的替换缓存（FAST '03） | [md](arcfast/arcfast.md) · [pdf](arcfast/arcfast.pdf) |

## 维护说明

- 翻译规则与流水线约定：[`_meta/RULES.md`](_meta/RULES.md)；处理进度：`_meta/progress.json`。
- 各目录的 `.work/`（整页渲染、提取文本、翻译分块、裁图候选）为中间产物，可整目录删除；重新生成用 `_meta/.venv/bin/python _meta/extract_pdf.py prep <pdf> <docdir>`。
- 重新生成某篇中文 PDF（在该篇目录内执行）：
  `pandoc <slug>.md -o <slug>.pdf --pdf-engine=xelatex -V CJKmainfont="Noto Sans CJK SC" -V CJKmonofont="Noto Sans Mono CJK SC" -V mainfont="DejaVu Sans" -V monofont="DejaVu Sans Mono" -V geometry:margin=2.2cm -V fontsize=11pt -V linkcolor=blue`
