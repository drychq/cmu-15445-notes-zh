# 第 16 讲：查询规划与优化 II（Query Planning & Optimization II）

> 译自 notes/16-optimization2.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md

## 1 多关系查询计划（Multi-Relation Query Plans）

对多关系查询计划而言，随着连接数量的增加，备选计划的数量会迅速增长。因此，必须限制搜索空间，才能在合理的时间内找到最优计划。处理这一搜索问题有两种思路：

- **生成式 / 自底向上（Generative / Bottom-up）**：从零开始，逐步向上构建计划，直到得到想要的结果。例子：IBM System R、DB2、MySQL、Postgres 以及大多数开源 DBMS。
- **变换式 / 自顶向下（Transformation / Top-down）**：从想要的结果出发，沿着树向下推导，找到能达成该目标的最优计划。例子：MSSQL、Greenplum、CockroachDB、Volcano。

### 自底向上优化示例——System R（Bottom-up optimization example）

先使用静态规则进行初步优化，然后用动态规划（dynamic programming）配合分治搜索方法确定各表的最佳连接顺序。大多数开源数据库系统都采用这种做法。

- 把查询拆分成若干块（block），并为每个块生成对应的逻辑算子
- 为每个逻辑算子生成一组实现它的物理算子
- 然后，迭代地构造一棵「左深」（left-deep）树，使执行该计划的估计工作量最小

### 自顶向下优化示例——Volcano（Top-down optimization example）

Volcano 优化器从一个初始逻辑查询计划出发，然后通过应用变换规则（transformation rules，逻辑到逻辑）和实现规则（implementation rules，逻辑到物理）来探索计划空间，递归地为子计划寻找等价表达式和最优实现。记忆化（memoization）可以避免对相同计划的重复探索。强制算子（enforcer）是一类物理算子，用于确保子计划或表达式的输出满足特定属性。

## 2 数据统计信息（Data Statistics）

### 直方图（Histograms）

真实数据往往是偏斜的，很难对其做出假设。然而，存储数据集中的每一个值代价高昂。减少内存用量的一种方式是把数据存成*直方图*（histogram），将多个值归为一组。图 1 展示了一个带桶（bucket）的图的例子。

![等宽直方图](images/p02-equi-width-histogram.png)

**图 1**：**等宽直方图（Equi-Width Histogram）**：第一幅图展示了整个数据集原始的频次计数。第二幅图是等宽直方图，它把相邻键的计数合并在一起，以降低存储开销。

另一种做法是使用*等深直方图*（equi-depth histogram），通过调整桶的宽度，使每个桶内出现次数的总和大致相同。图 2 展示了一个例子。

![等深直方图](images/p02-equi-depth-histogram.png)

**图 2**：**等深直方图（Equi-Depth Histogram）**——为了确保每个桶的计数大致相同，直方图会调整每个桶的取值范围。

如果某些键出现得非常频繁，一种做法是使用*端偏置直方图*（end-biased histogram）：用前 N-1 个桶存储最频繁那些键的精确计数，用最后一个桶存储其余所有值的平均频次。图 3 展示了一个例子。

![端偏置直方图](images/p03-end-biased-histogram.png)

**图 3**：**端偏置直方图（End-Biased Histogram）**——最频繁键的精确计数存放在前 N-1 个桶中，最后一个桶（R）存储其余所有值的平均频次。

一些系统会用*概要*（sketch）代替直方图来生成关于数据集的近似统计信息，例如 Count-Min Sketch 和 HyperLogLog。

### 采样（Sampling）

DBMS 可以使用*采样*（sampling），把谓词应用到分布与原表相近的一个子集上（见图 4）。具体有两种做法：维护样本的只读副本，或者直接对真实表采样。当底层表的变更量超过某个阈值（例如 10% 的元组）时，DBMS 就会更新样本。

![采样](images/p03-sampling.png)

**图 4**：**采样（Sampling）**——DBMS 不必用表中的十亿个值来估计选择率，而是可以从原表的一个子集推导出各谓词的选择率。

## 3 代价估计（Cost Estimations）

DBMS 使用代价模型（cost model）来估计执行一个计划的代价。这些模型会对一个查询的各个等价计划进行评估，帮助 DBMS 选出最优的那个。

查询的代价取决于若干底层指标，可分为物理代价与逻辑代价两类，包括：

- **CPU**：代价较小，但难以估计。
- **磁盘 I/O（Disk I/O）**：块传输的次数。
- **内存（Memory）**：使用的 DRAM 量。
- **网络（Network）**：发送的消息数。

穷举一个查询的所有合法计划对优化器来说实在太慢。单就连接而言，由于连接满足交换律和结合律，每个 n 路连接就有 4ⁿ 种不同的排列顺序。优化器必须限制搜索空间才能高效工作。

为了近似估计查询的代价，DBMS 会在内部的系统目录（catalog）中维护关于表、属性和索引的内部*统计信息*（statistics）。不同系统维护这些统计信息的方式各不相同。大多数系统通过维护一张内部统计信息表来避免即时计算，这些内部表随后可以在后台更新。

对每个关系 R，DBMS 维护以下信息：

- `N_R`：R 中的元组数量
- `V(A,R)`：属性 A 的不同取值个数

有了上述信息，优化器就能推导出*选择基数*（selection cardinality）统计量 `SC(A,R)`。选择基数是属性 A 取某个给定值的记录的平均数量，由 `N_R / V(A,R)` 给出。注意这假设了数据是均匀的。该假设常常并不成立，但它可以简化优化过程。

### 选择统计信息（Selection Statistics）

选择基数可用于确定给定输入将会选出的元组数量。

唯一键上的等值谓词很容易估计（见图 5）。图 6 展示了一个更复杂的谓词。

![简单谓词示例](images/p04-simple-predicate.png)

**图 5**：**简单谓词示例（Simple Predicate Example）**——在这个例子中，很容易确定该使用哪个索引，因为查询包含唯一键上的一个等值谓词。

![复杂谓词示例](images/p04-complex-predicate.png)

**图 6**：**复杂谓词示例（Complex Predicate Example）**——更复杂的谓词（如范围或合取）更难估计，因为各谓词的选择基数必须以非平凡的方式组合起来。

谓词 P 的*选择率*（selectivity，sel）是满足该谓词的元组所占的比例。计算选择率所用的公式取决于谓词的类型。复杂谓词的选择率很难准确估计，这可能给某些系统带来问题。图 7 展示了一个选择率计算的例子。

![取反查询的选择率示例](images/p04-negation-selectivity.png)

**图 7**：**取反查询的选择率示例（Selectivity of Negation Query Example）**——取反查询的选择率是用 1 减去正向查询的选择率得到的。在这个例子中，算出的结果为 4/5，是准确的。

注意，谓词的选择率等价于该谓词成立的概率。这使得许多选择率计算可以套用概率规则，在处理复杂谓词时尤其有用。例如，如果假设合取中涉及的多个谓词相互*独立*（independent），就可以把合取的总选择率计算为各个谓词选择率的乘积。

### 选择率计算假设（Selectivity Computation Assumptions）

在计算谓词的选择基数时，用到以下三条假设。

- **数据均匀（Uniform Data）**：除高频项（heavy hitters）外，各个值的分布是相同的。
- **谓词独立（Independent Predicates）**：各属性上的谓词相互独立。
- **包含原则（Containment Principle）**：连接键的域相互重叠，使得内层关系中的每个键也都存在于外表中。

真实数据往往并不满足这些假设。例如，*相关属性*（correlated attributes）会破坏谓词相互独立这一假设。

### 连接大小估计（Join Size Estimation）

对于关系 R 与 S 之间的连接，目标是确定 R 中的每个元组可能与 S 中多少个元组匹配，前提是假设内层关系中的每个键都存在于外表中。在估计连接大小时，我们采用与上文相同的三条假设。

在一般情形下，若 R 和 S 共享一个非主键属性 A，估计的连接基数约为 `(N_R × N_S) / max(V(A,S), V(A,R))`。

然而，估计误差很容易沿着查询计划传播：一个算子估计中的偏差可能在后续操作中级联并放大，导致整体代价估计失准，进而得到次优的查询计划。
