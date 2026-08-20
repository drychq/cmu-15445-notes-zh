# 第 15 讲：查询规划与优化（Query Planning & Optimization）

> 译自 notes/15-optimization1.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md

## 1 概述（Overview）

由于 SQL 是声明式的，查询只告诉 DBMS 要计算什么，而不说明如何计算。因此，DBMS 需要把一条 SQL 语句翻译成可执行的查询计划（query plan）。但查询计划中每个算子都有多种执行方式（例如各种连接算法），这些计划之间会存在性能差异。DBMS 优化器（optimizer）的职责就是为任意给定的查询挑选一个最优的计划。

查询优化器的第一个实现是 IBM System R，设计于 20 世纪 70 年代。在此之前，人们并不相信 DBMS 构造出的查询计划能胜过人类。System R 优化器中的许多概念与设计决策至今仍在使用。

查询优化是构建 DBMS 中最困难的部分。一些系统尝试运用机器学习来提高优化器的准确性与效率，但目前没有任何主流 DBMS 部署基于这种技术的优化器。

![架构概览](images/p01-architecture-overview.png)

**图 1**：**架构概览（Architecture Overview）**——应用程序连接到数据库系统并发送一条 SQL 查询，该查询可能会被重写成另一种格式。SQL 字符串被解析成组成语法树的词法单元（token）。绑定器（binder）通过查询系统目录（system catalog），把语法树中的命名对象转换为内部标识符。绑定器输出一个逻辑计划，它可能会被交给树重写器（tree rewriter）以补充额外的模式信息。逻辑计划被交给优化器，由优化器选出执行该计划最高效的方式。

### 逻辑计划与物理计划（Logical vs. Physical Plans）

优化器生成从*逻辑代数表达式*（logical algebra expression）到最优等价物理代数表达式的映射。逻辑计划大致等同于查询中的关系代数表达式。

*物理算子*（physical operator）为查询计划中的各个算子定义一种具体的执行策略，使用某条访问路径（access path）。物理计划可能取决于所处理数据的物理格式（如排序、压缩）。

从逻辑计划到物理计划并不总是存在一对一的映射。

![带注解的关系代数树形式的物理计划](images/p02-physical-plan-tree.png)

**图 2**：**以带注解的关系代数树表示的物理计划（Physical plan as an annotated relational algebra tree）**——可以把物理计划看作一棵关系代数树，树上注有物理实现所需的信息。

## 2 关系代数等价（Relational Algebra Equivalence）

查询优化的很大一部分依赖于这样一个底层概念：关系代数的高层性质在等价表达式之间保持不变。如果两个关系代数表达式生成相同的元组集合，它们就是*等价的*（equivalent）。

这种对逻辑计划底层关系代数表示进行变换的技术称为*查询重写*（query rewriting）。

关系代数等价的一个例子是*谓词下推*（predicate pushdown）：把谓词放到序列中的另一个位置执行，以避免不必要的工作。图 3 给出了谓词下推的示例。

## 3 查询优化的类型（Types of Query Optimization）

查询优化有两种高层策略。

1. 第一种方法是使用静态规则，即*启发式*（heuristics）。启发式规则将查询的各个部分与已知模式相匹配来组装计划。这些规则通过变换查询来消除低效之处。虽然这些规则可能需要查阅目录（catalog）来了解数据的结构，但它们从不需要检查数据本身。

2. 另一种方法是使用*基于代价的搜索*（cost-based search）：读取数据并估计执行各等价计划的代价。代价模型（cost model）会选出代价最低的计划。

## 4 逻辑查询优化（Logical Query Optimization）

利用模式匹配规则，把一个逻辑计划变换成等价的逻辑计划。

一些针对选择（selection）的优化包括：

- 谓词下推（Predicate Pushdown）——尽可能早地执行过滤。
- 重排谓词，让 DBMS 先应用选择率（selectivity）最高的谓词。
- 拆分合取谓词（Split Conjunctive Predicates）——把复杂谓词拆开并向下推。
- 用连接替换笛卡尔积（Replace Cartesian Products with Joins）——利用连接谓词把笛卡尔积变换成内连接。

谓词下推的示例见图 3。

![谓词下推](images/p03-predicate-pushdown.png)

**图 3**：**谓词下推（Predicate Pushdown）**——不必在连接之后再做过滤，而是可以更早地应用过滤，以便传入过滤器的元素更少（译注：原文如此，意指传入连接等后续算子的元素更少）。

一些针对投影（projection）的优化包括：

- 尽可能早地执行投影，以生成更小的元组、减少中间结果（*投影下推*，projection pushdown）。
- 把除了被请求或被需要的属性之外的所有属性都投影掉。
- 投影下推带来的优化效果取决于列的数量。

投影下推的示例见图 4。

![投影下推](images/p04-projection-pushdown.png)

**图 4**：**投影下推（Projection Pushdown）**——由于查询只要求学生姓名和 ID，DBMS 可以在执行连接之前先去掉这两列之外的所有列。

## 5 基于代价的查询优化（Cost-Based Query Optimization）

在完成基于规则的重写之后，DBMS 会为该查询枚举不同的计划并估计它们的代价。在穷尽所有计划或达到某个超时限制之后，它为查询选出最好的计划。

## 6 代价估计（Cost Estimations）

DBMS 使用代价模型（cost model）来估计执行一个计划的代价。这些模型评估同一查询的各个等价计划，帮助 DBMS 选出其中最优的一个。

查询的代价取决于若干底层指标，分为物理代价与逻辑代价两类，包括：

- **CPU**：代价小，但很难估计。
- **磁盘 I/O**：块传输的次数。
- **内存**：使用的 DRAM 量。
- **网络**：发送的消息数。

穷举一个查询的所有合法计划对优化器来说实在太慢。仅就连接而言（连接满足交换律和结合律），每个 n 路连接就有 4^n 种不同的排序方式。优化器必须限制搜索空间才能高效工作。

为了近似估计查询的代价，DBMS 在内部目录中维护关于表、属性和索引的内部*统计信息*（statistics）。不同系统以不同方式维护这些统计信息。大多数系统通过维护一张内部统计信息表来避免即时（on-the-fly）计算，这些内部表随后可以在后台更新。

对每个关系 R，DBMS 维护以下信息：

- `N_R`：R 中的元组数量
- `V(A, R)`：属性 A 的不同取值数量

利用上面列出的信息，优化器可以推导出*选择基数*（selection cardinality）统计量 `SC(A, R)`。选择基数是属性 A 取某个值的记录的平均数量，由 `N_R / V(A, R)` 给出。注意这假设了数据均匀性（data uniformity）。这一假设常常并不成立，但它简化了优化过程。

## 7 搜索终止（Search Termination）

优化器必须决定何时停止探索新计划。常见的终止条件包括：

- 墙钟时间（Wall-clock Time）：运行固定时长后停止。
- 代价阈值（Cost Threshold）：找到代价低于某个阈值的计划后停止。
- 穷尽（Exhaustion）：没有更多可枚举的计划时停止。
- 变换次数（Transformation Count）：应用固定数量的规则后停止。

## 8 访问路径变换（Access Path Transformation）

优化器选择能把从基关系（base relation）检索数据的代价降到最低的访问方法（access method），并可能重排谓词的求值顺序。

关键的代价因素包括：

- 谓词选择率
- 数据结构（例如 B+ 树 vs. 哈希索引）
- 表或索引的排序顺序
- 数据特性（例如 `INCLUDE`、Zone Map）
- 压缩与编码

## 9 单关系查询计划（Single-Relation Query Plans）

对单关系查询计划来说，最大的难点是选出最佳访问方法（即顺序扫描、二分搜索、索引扫描等）。大多数新的数据库系统只用启发式规则来挑选访问方法，而不是使用复杂精细的代价模型。

对 OLTP 查询来说这尤其容易，因为它们是 *sargable* 的（Search Argument Able，可用作搜索参数），这意味着存在一个可以为该查询选定的最佳索引。这也可以用简单的启发式规则来实现。

## 10 多关系查询计划（Multi-Relation Query Plans）

对多关系查询计划来说，随着连接数量增加，可选计划的数量会迅速增长。因此，必须限制搜索空间，才能在合理的时间内找到最优计划。处理这一搜索问题有两种思路：

- **生成式 / 自底向上（Generative / Bottom-up）**：从零开始，逐步构建计划，直到得到想要的结果。例子：IBM System R、DB2、MySQL、Postgres 以及大多数开源 DBMS。
- **变换式 / 自顶向下（Transformation / Top-down）**：从想要的结果出发，沿着树向下寻找能达成该目标的最优计划。例子：MSSQL、Greenplum、CockroachDB、Volcano。

## 11 自底向上优化示例——System R（Bottom-up optimization example - System R）

先用静态规则做初始优化，然后用动态规划、以分治的搜索方法确定各表的最佳连接顺序。大多数开源数据库系统都是这样做的。

- 把查询拆分成若干块（block），并为每个块生成逻辑算子
- 为每个逻辑算子生成一组实现它的物理算子
- 然后，迭代地构造一棵使计划执行工作量估计值最小的「左深」（left-deep）树

## 12 自顶向下优化示例——Volcano（Top-down optimization example - Volcano）

Volcano 优化器从一个初始的逻辑查询计划出发，然后通过应用变换规则（逻辑到逻辑）与实现规则（逻辑到物理）来探索计划空间，递归地为子计划寻找等价表达式与最优实现。记忆化（memoization）避免了对相同计划的重复探索。

- 在搜索过程中记录全局最优计划。
- 在规划期间把数据的物理性质当作一等实体（first-class entities）对待。

![示例逻辑规则](images/p06-logical-rules.png)

**图 5**：**示例逻辑规则（Example Logical Rules）**——系统中的规则集合定义了优化器所操作的搜索空间。

## 13 嵌套子查询（Nested Sub-Queries）

DBMS 把 WHERE 子句中的嵌套子查询当作接受参数并返回单个值或一组值的函数来处理。

- 通过去关联（de-correlating）和/或展平（flattening）嵌套子查询来重写查询。示例见图 6。
- 分解嵌套查询，并把结果存入临时表。示例见图 7。

```sql
SELECT name FROM sailors AS S
 WHERE EXISTS (
    SELECT * FROM reserves AS R
     WHERE S.sid = R.sid
       AND R.day = '2018-10-15'
 )
```

↓

```sql
SELECT name
  FROM sailors AS S, reserves AS R
 WHERE S.sid = R.sid
   AND R.day = '2018-10-15'
```

**图 6**：**子查询优化——重写（Subquery Optimization - Rewriting）**——通过把子查询重写为 JOIN，前一个查询可以被改写成后一个查询。以这种方式去掉一层嵌套，实际上就*展平*（flatten）了查询。（原图中前一查询的关联谓词 `S.sid = R.sid` 被红框标出。）

![子查询优化——分解](images/p07-subquery-decomposition.png)

**图 7**：**子查询优化——分解（Subquery Optimization - Decomposition）**——对于带子查询的复杂查询，DBMS 优化器可以把原查询拆分成若干块（block），一次专注于优化其中一个块。在这个例子中，优化器把一个带嵌套聚合的查询分解开：把嵌套查询提取成独立的查询，随后用其结果来实现原查询的逻辑。

## 14 表达式重写（Expression Rewriting）

优化器把查询的表达式（例如 WHERE/ON 子句中的谓词）变换成一个最小的表达式集合。

- 搜索与某个模式匹配的表达式。
- 找到匹配后，重写该表达式。
- 当不再有可匹配的规则时停止。

表达式重写的一些例子：

- 不可能谓词（impossible predicates），见图 8。
- 合并谓词（merging predicates），见图 9。

*Impossible / Unnecessary Predicates*（不可能 / 不必要的谓词）

```sql
SELECT * FROM A WHERE 1 = 0;
```

**图 8**：**不可能谓词（Impossible Predicates）**——如有可能，在优化阶段就对表达式求值。

```sql
SELECT * FROM A
 WHERE val BETWEEN 1 AND 100
    OR val BETWEEN 50 AND 150;
```

```sql
SELECT * FROM A
 WHERE val BETWEEN 1 AND 150;
```

**图 9**：**合并谓词（Merging Predicates）**——查询 1 中的 WHERE 谓词存在冗余，因为它要找的其实就是 1 到 150 之间的任意值。查询 2 展示了表达查询 1 需求的更简洁写法。
