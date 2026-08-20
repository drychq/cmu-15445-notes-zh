# 第 22 讲：数据库故障恢复（Database Crash Recovery）

> 译自 notes/22-recovery.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md

## 1 故障恢复（Crash Recovery）

DBMS 依靠其恢复算法来确保即使发生故障，数据库一致性、事务原子性与持久性也能得到保证。每个恢复算法都由两部分组成：

- 正常事务处理期间的动作，用于确保 DBMS 能够从故障中恢复；
- 故障发生之后的动作，用于把数据库恢复到能确保事务原子性、一致性与持久性的状态。

数据库韧性的关键在于对事务完整性与持久性的管理，尤其是在故障场景下。这一基础概念为引入 ARIES 恢复算法做好了铺垫。

利用语义的恢复与隔离算法（**A**lgorithms for **R**ecovery and **I**solation **E**xploiting **S**emantics，ARIES）是 IBM 研究院在 20 世纪 90 年代初为 DB2 系统开发的一种恢复算法。

ARIES 恢复协议中有三个关键概念：

- **预写日志（Write Ahead Logging）**：任何更改都要先记录到稳定存储上的日志中，然后才把数据库更改写入磁盘（STEAL + NO-FORCE 策略：允许把含未提交更改的脏页写出到磁盘，且提交时不强制把数据页刷盘）。
- **重做期间重复历史（Repeating History During Redo）**：重启时，重演各项动作，把数据库恢复到崩溃前的确切状态。
- **撤销期间记录更改（Logging Changes During Undo）**：把撤销动作记录到日志中，确保在故障反复发生的情况下动作不会被重复执行。

## 2 WAL 记录（WAL Records）

预写日志（write-ahead log，WAL）记录扩展了 DBMS 的日志记录格式，加入了一个全局唯一的*日志序列号*（log sequence number，LSN）。所有日志记录都有 LSN。图 1 给出了带 LSN 的日志记录如何写入的高层示意图。

每个数据页都包含一个 `pageLSN`，即最近一次对该页更新的 LSN。每当事务修改页中的记录时，`pageLSN` 都会被更新。

DBMS 还会跟踪迄今为止已刷盘的最大 *LSN*（`flushedLSN`）。每当 DBMS 把 WAL 缓冲区写出到磁盘时，就会更新内存中的 `flushedLSN`。

系统中的各个组件都会跟踪与自己相关的 **LSN**。第 2 节汇总了这些 LSN。

## 3 正常执行（Normal Execution）

每个事务都会执行一连串的读和写，最后以提交或中止收尾。恢复算法所必须掌握的正是这一事件序列。

![写入日志记录示意图](images/p02-writing-log-records.png)

**图 1**：写入日志记录（Writing Log Records）——每个 WAL 都有一个 LSN 计数器，每一步都会递增。页上还保存一个 pageLSN，存放最近一次更新该页的日志记录。flushedLSN 是指向最后一条已写出到磁盘的 LSN 的指针。DBMS 在能把页 i 写入磁盘之前，必须至少把日志刷到 `pageLSN_i` ≤ `flushedLSN` 成立的位置。MasterRecord（主记录）指向最近一次成功通过的检查点。

| 名称（Name） | 位置（Location） | 定义（Definition） |
|---|---|---|
| `flushedLSN` | 内存 | 磁盘日志中的最后一条 LSN |
| `pageLSN` | `page_x` | 对 `page_x` 的最新更新 |
| `recLSN` | 脏页表（Dirty Page Table） | 自 `page_x` 上次刷盘以来对它的最旧更新 |
| `lastLSN` | 活跃事务表（Active Transaction Table） | 事务 `T_i` 的最新记录（由事务管理） |
| `MasterRecord` | 磁盘 | 最近一次检查点的 LSN |

**表 1**：日志序列号类型（Log Sequence Number Types）——DBMS 在其内部组件与数据结构中维护的各种 LSN 的清单。

### 事务提交（Transaction Commit）

当事务要提交时，DBMS 首先把 `COMMIT` 记录写入内存中的日志缓冲区。然后 DBMS 把直到并包括该事务 `COMMIT` 记录在内的所有日志记录刷到磁盘。注意，这些日志刷盘是顺序的、同步的磁盘写入。每个日志页中可以有多条日志记录。图 2 给出了事务提交的示意图。

一旦 `COMMIT` 记录安全地存储到磁盘上，DBMS 就向应用程序返回该事务已提交的确认。在之后的某个时间点，DBMS 会向日志写入一条特殊的 `TXN-END` 记录。它表示该事务在系统中已经彻底结束，不会再有属于它的日志记录。这些 `TXN-END` 记录用于内部簿记，不需要立即刷盘。

### 事务中止（Transaction Abort）

中止一个事务，是 ARIES 撤销操作只作用于单个事务的特例。

日志记录中新增了一个名为 `prevLSN` 的字段，对应该事务的前一条 LSN。DBMS 利用这些 `prevLSN` 值为每个事务维护一个链表，从而更容易在日志中回溯找到该事务的各条记录。

![事务提交示意图](images/p03-transaction-commit.png)

**图 2**：事务提交（Transaction Commit）——事务提交（015）之后，日志被刷出，`flushedLSN` 被修改为指向最后生成的那条日志记录。在之后的某个时间点，一条事务结束消息会被写入日志，表明该事务不会再出现。之后我们就可以把内存中的日志裁剪到 flushedLSN 为止。

此外还引入了一种称为*补偿日志记录*（compensation log record，CLR）的新记录类型。CLR 描述的是为撤销先前某条更新记录的动作而采取的动作。它拥有更新日志记录的全部字段，外加一个 *undoNextLSN* 指针（即下一条待撤销的 LSN）。DBMS 像添加任何其他记录一样把 CLR 添加到日志中，但 CLR 永远不需要被撤销。此外，DBMS 在通知应用程序事务已中止之前，不会等待 CLR 刷到磁盘。这种做法确保了事务管理的高效，尤其是在涉及事务回滚的场景中。

要中止一个事务，DBMS 首先向内存中的日志缓冲区追加一条 `ABORT` 记录。然后它按相反顺序撤销该事务的各次更新，以从数据库中消除其影响。对每一次被撤销的更新，DBMS 都会在日志中创建一条 **CLR** 条目并恢复旧值。当该中止事务的所有更新都被回退之后，DBMS 再写入一条 `TXN-END` 日志记录。图 3 给出了这一过程的示意图。

## 4 检查点（Checkpointing）

DBMS 会周期性地生成*检查点*（checkpoints），把缓冲池中的脏页写出到磁盘。这样做是为了尽量减少恢复时需要重放的日志量。

下面首先讨论的两种阻塞式检查点方法会在检查点过程中暂停事务。这种暂停是必要的，用来确保 DBMS 不会在检查点期间漏掉对页的更新。随后再介绍一种更好的方法，它允许事务在检查点期间继续执行，但要求 DBMS 记录额外信息，以确定自己可能漏掉了哪些更新。

### 非模糊检查点（Non-Fuzzy Checkpoints）

DBMS 在生成检查点时会停止事务和查询的执行，以确保写入磁盘的是数据库的一致快照。这与上一讲讨论的方法相同：

- 阻止任何新事务开始。
- 等待所有活跃事务执行完毕。
- 把脏页刷到磁盘。

![事务中止 CLR 示例](images/p04-transaction-abort-clr.png)

**图 3**：事务中止（Transaction Abort）——DBMS 为事务创建的每条日志记录维护 LSN 和 prevLSN。当事务中止时，之前的所有更改都会被回退。在这些回退更改的日志条目到达磁盘之后，DBMS 为该中止的事务向日志追加 `TXN-END` 记录。

尽管这一过程会影响运行时性能，它却显著简化了恢复。

### 稍好一些的阻塞式检查点（Slightly Better Blocking Checkpoints）

与前一种检查点方案类似，区别在于 DBMS 不必等待活跃事务执行完毕。DBMS 现在会记录检查点开始时刻的内部系统状态。

- 阻止任何新事务开始。
- 在 DBMS 生成检查点期间暂停事务。

检查点过程需要在其开始时记录内部状态。这包括两个关键组件：跟踪进行中事务的活跃事务表（Active Transaction Table，ATT），以及列出所有已修改但尚未写入磁盘的页的脏页表（Dirty Page Table，DPT）。

**活跃事务表（Active Transaction Table，ATT）**：ATT 表示 DBMS 中正在活跃运行的事务的状态。当 DBMS 为某个事务完成提交/中止过程之后，该事务的条目就会被移除。对每个事务条目，ATT 包含以下信息：

- `transactionId`：唯一的事务标识符
- `status`：事务当前的「模式」（**R**unning 运行中、**C**ommitting 提交中、**U**ndo Candidate 撤销候选）。
- `lastLSN`：该事务写出的最近一条 LSN

注意，ATT 包含所有还没有 `TXN-END` 日志记录的事务，其中既包括已提交的事务，也包括已中止的事务。

**脏页表（Dirty Page Table，DPT）**：DPT 包含关于缓冲池中被未提交事务修改过的页的信息。每个脏页对应一个条目，其中含有 `recLSN`（即最早导致该页变脏的那条日志记录的 LSN）。

DPT 包含缓冲池中所有的脏页。至于这些更改是由正在运行、已提交还是已中止的事务造成的，并不重要。

总体而言，ATT 和 DPT 在检查点和恢复两个过程中都至关重要。在生成检查点时，它们捕获数据库的当前状态：ATT 跟踪活跃事务，DPT 列出尚未刷盘的已修改页。在恢复时（例如使用 ARIES 协议时），这两张表帮助把数据库还原到崩溃前的一致状态。

### 模糊检查点（Fuzzy Checkpoints）

*模糊检查点*（fuzzy checkpoint）是指 DBMS 允许其他事务继续运行的检查点。这正是 ARIES 在其协议中采用的方式。

DBMS 使用额外的日志记录来跟踪检查点的边界：

- `<CHECKPOINT-BEGIN>`：表示检查点的开始。此时 DBMS 对当前的 ATT 和 DPT 拍摄快照，供 `<CHECKPOINT-END>` 记录引用。在检查点启动之后才开始的事务不会被包含进 ATT。
- `<CHECKPOINT-END>`：表示检查点已完成。它包含恰在写入 `<CHECKPOINT-BEGIN>` 日志记录那一刻捕获的 ATT + DPT。

检查点完成后，`<CHECKPOINT-BEGIN>` 记录的 LSN 会被记入 MasterRecord。

模糊检查点在性能与可恢复性之间取得了平衡：既尽量减少对事务的干扰，又仍然捕获足够的恢复信息。

## 5 ARIES 恢复（ARIES Recovery）

ARIES 协议由三个阶段组成。崩溃后启动时，DBMS 将按图 4 所示执行以下阶段：

1. **分析（Analysis）**：读取 WAL，找出崩溃时缓冲池中的脏页以及活跃的事务。分析阶段结束时，*ATT* 告诉 DBMS 崩溃时哪些事务是活跃的；*DPT* 告诉 DBMS 哪些脏页可能尚未写到磁盘。
2. **重做（Redo）**：从日志中某个合适的位置开始，重复所有动作（即使是将要中止的事务的动作）。
3. **撤销（Undo）**：回退崩溃前未提交事务的动作。

### 分析阶段（Analysis Phase）

从通过数据库的 `MasterRecord` *LSN* 找到的最近一次检查点开始。

1. 从该检查点开始正向扫描日志。
2. 如果 DBMS 发现一条 `TXN-END` 记录，就把它对应的事务从 ATT 中移除。
3. 对所有其他记录，把事务加入 ATT 并把状态置为 **UNDO**；遇到提交时，再把事务状态改为 **COMMIT**。
4. 对于 `UPDATE` 日志记录，如果页 P 不在 DPT 中，就把 P 加入 DPT，并把 P 的 `recLSN` 设为该日志记录的 *LSN*。

### 重做阶段（Redo Phase）

此阶段的目标是让 DBMS 重复历史，把自身状态重建到崩溃那一刻。它会重新应用所有更新（包括已中止事务的更新），并重做 **CLR**。

DBMS 从包含 DPT 中最小 `recLSN` 的那条日志记录开始正向扫描。对于每条带有给定 *LSN* 的更新日志记录或 CLR，DBMS 都会重新应用其更新，除非：

- 受影响的页不在 DPT 中，**或**
- 受影响的页在 DPT 中，但该日志记录的 LSN 小于该页的 `recLSN`（说明该更新已经传播到磁盘），**或**
- 受影响的（磁盘上的）`pageLSN` ≥ *LSN*。（注意，我们必须从磁盘取回该页才能读到页上的值。）

![ARIES 恢复三阶段时间线](images/p06-aries-recovery-phases.png)

**图 4**：ARIES 恢复（ARIES Recovery）——DBMS 从通过 `MasterRecord` 找到的最后一个 `BEGIN-CHECKPOINT` 开始检查日志，以此启动恢复过程。随后它开始分析阶段，沿时间正向扫描，构建出 ATT 和 DPT。在重做阶段，算法跳到最小的 recLSN，它是可能修改过某个未写入磁盘的页的最旧日志记录。然后 DBMS 从最小 recLSN 开始应用所有更改。撤销阶段从崩溃时仍活跃的事务的最旧日志记录开始，回退直到该点为止的所有更改。

要重做一个动作，DBMS 重新应用日志记录中的更改，然后把受影响页的 *pageLSN* 设为该日志记录的 *LSN*。此外，这里没有额外的日志写入，也没有强制刷盘。

在重做阶段结束时，为所有状态为 COMMIT 的事务写入 `TXN-END` 日志记录，并把它们从 ATT 中移除。

### 撤销阶段（Undo Phase）

在最后一个阶段，DBMS 回退崩溃时刻所有活跃的事务，也就是分析阶段之后 ATT 中所有状态为 UNDO 的事务。

DBMS 按 *LSN* 逆序处理这些事务，并利用 `lastLSN` 加速遍历。每一步都选取 ATT 中所有事务里最大的那个 lastLSN。在回退某个事务的更新时，DBMS 为每次修改向日志写入一条 CLR 条目。

一旦最后一个事务被成功中止，DBMS 就把日志刷出，然后便可以开始处理新的事务了。
