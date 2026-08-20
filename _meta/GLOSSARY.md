# 术语表（GLOSSARY）

翻译 `notes/` 讲义时的权威术语对照。首次出现用「中文（English）」，之后按语境简化；带 ✓ 缩写列的术语在首次给出全称后可直接用缩写。各篇新增术语由主控代理合并到文末「补充术语」。

## 基础与关系模型

| English | 中文 | 备注 |
|---|---|---|
| database management system (DBMS) | 数据库管理系统 | 缩写 DBMS ✓ |
| relational model | 关系模型 | |
| relation | 关系 | |
| tuple | 元组 | |
| attribute | 属性 | |
| domain | 域 | |
| primary key | 主键 | |
| foreign key | 外键 | |
| schema | 模式 | 上下文明确时可保留英文 |
| view | 视图 | |
| constraint | 约束 | |
| relational algebra | 关系代数 | |
| selection | 选择 | 关系代数 σ |
| projection | 投影 | 关系代数 π |
| predicate | 谓词 | |
| stored procedure | 存储过程 | |
| user-defined function (UDF) | 用户自定义函数 | |
| window function | 窗口函数 | |
| common table expression (CTE) | 公用表表达式 | |

## 存储与缓冲

| English | 中文 | 备注 |
|---|---|---|
| disk-oriented | 面向磁盘的 | |
| in-memory | 内存型 | |
| page | 页 | |
| page id | 页号 | 代码语境保留 page id |
| frame | 帧 | |
| heap file | 堆文件 | |
| page directory | 页目录 | |
| slotted pages | 槽式页 | |
| log-structured | 日志结构 | |
| index-organized | 索引组织 | |
| record id | 记录 ID | |
| overflow page | 溢出页 | |
| buffer pool | 缓冲池 | |
| buffer pool manager | 缓冲池管理器 | |
| page table | 页表 | 缓冲池语境 |
| pin | 固定（pin） | 动词语境可写 pin 住 |
| dirty page | 脏页 | |
| eviction | 淘汰 | |
| replacement policy | 替换策略 | |
| prefetching | 预取 | |
| scan sharing | 扫描共享 | |
| write-back / write-through cache | 写回 / 写穿缓存 | |
| memory-mapped file (mmap) | 内存映射文件 | 缩写 mmap ✓ |
| row store / column store | 行存 / 列存 | |
| OLTP / OLAP | 联机事务处理 / 联机分析处理 | 首次后直接用缩写 |
| workload | 负载 | |
| compression | 压缩 | |
| dictionary compression | 字典压缩 | |

## 索引与数据结构

| English | 中文 | 备注 |
|---|---|---|
| B+Tree | B+ 树 | |
| inner node / leaf node | 内部节点 / 叶节点 | |
| split / merge | 分裂 / 合并 | B+ 树操作 |
| redistribute | 重分配 | |
| hash table | 哈希表 | |
| hash function | 哈希函数 | |
| static / dynamic hashing | 静态 / 动态哈希 | |
| linear probing | 线性探测 | |
| open addressing | 开放寻址 | |
| chained hashing | 链式哈希 | |
| extendible hashing | 可扩展哈希 | |
| linear hashing | 线性哈希 | |
| cuckoo hashing | 布谷鸟哈希 | |
| robin hood hashing | 罗宾汉哈希 | |
| bloom filter | 布隆过滤器 | |
| skip list | 跳表 | |
| trie | 前缀树（trie） | |
| radix tree | 基数树 | |
| inverted index | 倒排索引 | |
| clustered index | 聚簇索引 | |
| covering index | 覆盖索引 | |
| latch | 闩锁 | 与 lock（锁）严格区分 |
| latch crabbing / coupling | 闩锁爬行 / 闩锁耦合 | |
| lock | 锁 | 事务级；与 latch 区分 |

## 查询执行与优化

| English | 中文 | 备注 |
|---|---|---|
| query plan | 查询计划 | |
| logical / physical plan | 逻辑计划 / 物理计划 | |
| operator | 算子 | |
| iterator model / Volcano model | 迭代器模型 / 火山模型 | |
| materialization model | 物化模型 | |
| vectorization model | 向量化模型 | |
| pipeline | 流水线 | |
| pipeline breaker | 流水线断点算子 | 需要物化全部输入的算子 |
| access method | 访问方法 | |
| sequential scan | 顺序扫描 | |
| index scan | 索引扫描 | |
| external merge sort | 外部归并排序 | |
| run | 归并段（run） | 排序语境 |
| aggregation | 聚合 | |
| nested loop join | 嵌套循环连接 | |
| block / index nested loop join | 块 / 索引嵌套循环连接 | |
| sort-merge join | 排序归并连接 | |
| hash join | 哈希连接 | |
| build / probe | 构建 / 探测 | 哈希连接两阶段 |
| partition | 分区 | |
| optimizer | 优化器 | |
| cost model | 代价模型 | |
| cardinality | 基数 | |
| selectivity | 选择率 | |
| statistics | 统计信息 | |
| histogram | 直方图 | |
| heuristic | 启发式 | |
| rule-based / cost-based | 基于规则 / 基于代价 | |
| predicate pushdown | 谓词下推 | |
| nested subquery | 嵌套子查询 | |

## 事务与并发控制

| English | 中文 | 备注 |
|---|---|---|
| transaction | 事务 | |
| ACID | 原子性、一致性、隔离性、持久性 | 首次展开，之后用 ACID |
| atomicity / consistency / isolation / durability | 原子性 / 一致性 / 隔离性 / 持久性 | |
| concurrency control | 并发控制 | |
| serializability | 可串行化 | |
| conflict / view serializable | 冲突 / 视图可串行化 | |
| schedule | 调度 | |
| interleaving | 交错执行 | |
| two-phase locking (2PL) | 两阶段锁 | 缩写 2PL ✓ |
| growing / shrinking phase | 增长阶段 / 收缩阶段 | |
| strict 2PL | 严格两阶段锁 | |
| cascading abort | 级联中止 | |
| deadlock | 死锁 | |
| deadlock detection / prevention | 死锁检测 / 死锁预防 | |
| waits-for graph | 等待图 | |
| WAIT-DIE / WOUND-WAIT | 等待-死亡 / 击伤-等待 | 保留英文并加中文注 |
| intention lock | 意向锁 | |
| lock granularity | 锁粒度 | |
| lock escalation | 锁升级 | |
| timestamp ordering (T/O) | 时间戳排序 | 缩写 T/O ✓ |
| optimistic concurrency control (OCC) | 乐观并发控制 | 缩写 OCC ✓ |
| validation | 验证 | OCC 阶段 |
| multi-version concurrency control (MVCC) | 多版本并发控制 | 缩写 MVCC ✓ |
| version chain | 版本链 | |
| snapshot isolation | 快照隔离 | |
| write skew | 写偏斜 | |
| garbage collection | 垃圾回收 | |
| isolation level | 隔离级别 | |
| dirty read | 脏读 | |
| unrepeatable read | 不可重复读 | |
| phantom read | 幻读 | |
| lost update | 丢失更新 | |
| read uncommitted / read committed / repeatable read / serializable | 读未提交 / 读已提交 / 可重复读 / 可串行化 | 隔离级别名 |

## 日志恢复与分布式

| English | 中文 | 备注 |
|---|---|---|
| write-ahead logging (WAL) | 预写日志 | 缩写 WAL ✓ |
| redo / undo | 重做 / 撤销 | |
| commit / abort | 提交 / 中止 | |
| rollback | 回滚 | |
| checkpoint | 检查点 | |
| fuzzy checkpoint | 模糊检查点 | |
| shadow paging | 影子分页 | |
| steal / no-steal | steal / no-steal 策略 | 保留英文，首次加中文解释 |
| force / no-force | force / no-force 策略 | 同上 |
| ARIES | ARIES | 恢复算法名，不翻 |
| log sequence number (LSN) | 日志序列号 | 缩写 LSN ✓ |
| compensation log record (CLR) | 补偿日志记录 | 缩写 CLR ✓ |
| group commit | 组提交 | |
| replication | 复制 | |
| partitioning / sharding | 分区 / 分片 | |
| consistent hashing | 一致性哈希 | |
| two-phase commit (2PC) | 两阶段提交 | 缩写 2PC ✓ |
| consensus | 共识 | |
| Paxos / Raft | Paxos / Raft | 协议名，不翻 |
| coordinator / participant | 协调者 / 参与者 | |
| shared-nothing / shared-disk | 无共享 / 共享磁盘架构 | |
| eventual consistency | 最终一致性 | |

## 补充术语（各讲新增）

| English | 中文 | 来源 |
|---|---|---|
| spatial control | 空间控制 | 04 |
| temporal control | 时间控制 | 04 |
| least recently used (LRU) | 最近最少使用（LRU） | 04 |
| least-frequently used (LFU) | 最不经常使用（LFU） | 04 |
| reference bit | 引用位 | 04 |
| clock hand | 时钟指针 | 04 |
| sequential flooding | 顺序泛洪 | 04 |
| ghost cache / ghost list | 幽灵缓存 / 幽灵列表 | 04 |
| thrashing | 抖动 | 04 |
| localization | 局部化 | 04 |
| priority hints | 优先级提示 | 04 |
| ARC (Adaptive Replacement Cache) | 自适应替换缓存（ARC） | 04 |
| recency | 新近性 | 04 |
| background writing | 后台写入 | 04 |
| direct I/O | 直接 I/O | 04 |
| TLB shootdown | TLB 击落 | 04 |
| tuple-oriented storage | 面向元组的存储 | 05 |
| slot array | 槽数组 | 05 |
| MemTable / SSTable / SummaryTable | MemTable / SSTable / SummaryTable（保留英文） | 05 |
| log-structured file system (LSFS) | 日志结构文件系统（LSFS） | 05 |
| log-structured merge tree (LSM Tree) | 日志结构合并树（LSM 树） | 05 |
| compaction | 压实 | 05 |
| universal / level compaction | 通用压实 / 层级压实 | 05 |
| write amplification | 写放大 | 05 |
| append-only | 仅追加 | 05 |
| fragmentation | 碎片化 | 05 |
| cursor | 游标 | 05 |
| associative array | 关联数组 | 07 |
| collision | 冲突 | 07 |
| bucket | 桶 | 07 |
| slot | 槽 | 07 |
| load factor | 负载因子 | 07 |
| primary clustering | 一次聚集 | 07 |
| tombstone | 墓碑 | 07 |
| split pointer | 分裂指针 | 07 |
| global depth / local depth | 全局深度 / 局部深度 | 07 |
| seed | 种子 | 07 |
| flat file | 平面文件 | 01 |
| strawman | 稻草人方案 | 01 |
| entity | 实体 | 01 |
| data model | 数据模型 | 01 |
| data independence | 数据独立性 | 01 |
| n-ary relation | n 元关系 | 01 |
| identity column | 标识列 | 01 |
| data manipulation language (DML) | 数据操纵语言 | 01 |
| procedural / declarative | 过程式 / 声明式 | 01 |
| bag | 多重集（bag） | 01 |
| union / intersection / difference / product | 并 / 交 / 差 / 积（关系代数运算） | 01 |
| conjunction / disjunction | 合取 / 析取 | 01 |
| nearest-neighbor (NN) search | 最近邻搜索 | 01 |
| embedding | 嵌入 | 01 |
| declarative / imperative language | 声明式 / 命令式语言 | 02 |
| Data Definition Language (DDL) | 数据定义语言 | 02 |
| Data Control Language (DCL) | 数据控制语言 | 02 |
| grouping sets | 分组集 | 02 |
| lateral join | 侧向连接 | 02 |
| output redirection | 输出重定向 | 02 |
| Turing-complete | 图灵完备 | 02 |
| demand paging | 按需调页 | arcfast |
| hit ratio / miss rate | 命中率 / 未命中率 | arcfast |
| fixed replacement policy | 固定替换策略 | arcfast |
| empirically universal | 经验上通用 | arcfast |
| scan-resistant | 抗扫描的 | arcfast |
| cache directory | 缓存目录 | arcfast |
| learning rule / learning rate | 学习规则 / 学习率 | arcfast |
| adaptation parameter | 自适应参数 | arcfast |
| target size | 目标大小 | arcfast |
| temporal locality | 时间局部性 | arcfast |
| Independent Reference Model (IRM) | 独立引用模型（IRM） | arcfast |
| LRU Stack Depth Distribution (SDD) | LRU 栈深度分布（SDD） | arcfast |
| Correlated Information Period (CIP) | 相关信息周期（CIP） | arcfast |
| shadow cache | 影子缓存 | arcfast |
| exponential smoothing | 指数平滑 | arcfast |
| cold start | 冷启动 | arcfast |
| volatile / non-volatile | 易失性 / 非易失性 | 03 |
| byte-addressable / block-addressable | 字节寻址 / 块（页）寻址 | 03 |
| random / sequential access | 随机访问 / 顺序访问 | 03 |
| directory page | 目录页 | 03 |
| execution engine | 执行引擎 | 03 |
| storage manager | 存储管理器 | 03 |
| self-contained | 自包含 | 03 |
| index-oriented | 面向索引 | 03，与 index-organized（索引组织）同义 |
| record identifier | 记录标识符 | 03 |
| word aligned | 字对齐 | 03 |
| external value storage | 外部值存储 | 03 |
| fixed-point decimal | 定点小数 | 03 |
| page fault | 缺页错误 | 03 |
| HTAP (Hybrid Transaction + Analytical Processing) | 混合事务与分析处理（HTAP） | 06 |
| N-Ary Storage Model (NSM) | N 元存储模型（NSM） | 06 |
| Decomposition Storage Model (DSM) | 分解存储模型（DSM） | 06 |
| Partition Attributes Across (PAX) | 属性跨页分区（PAX） | 06 |
| row group | 行组 | 06 |
| fixed-length offsets | 定长偏移 | 06 |
| embedded tuple ids | 内嵌元组 ID | 06 |
| late materialization | 延迟物化 | 06 |
| lossless / lossy | 无损 / 有损 | 06 |
| naive compression | 朴素压缩 | 06 |
| run-length encoding (RLE) | 游程编码（RLE） | 06 |
| bit-packing encoding | 位打包编码 | 06 |
| patching / mostly encoding | 补丁 / Mostly 编码 | 06 |
| bitmap encoding | 位图编码 | 06 |
| delta encoding | 差分编码 | 06 |
| dictionary encoding | 字典编码 | 06 |
| order-preserving encoding | 保序编码 | 06 |
| blind write | 盲写 | 06 |
| range scan | 范围扫描 | 08 |
| partial key lookup | 部分键查找 | 08 |
| fanout | 扇出 | 08 |
| m-way search tree | m 路搜索树 | 08 |
| sibling pointer | 兄弟指针 | 08 |
| guide post / signpost | 路标 | 08 |
| composite index | 复合索引 | 08 |
| unclustered index | 非聚簇索引 | 08 |
| point query | 点查询 | 08 |
| merge threshold | 合并阈值 | 08 |
| intra-node search | 节点内搜索 | 08 |
| interpolation search | 插值搜索 | 08 |
| prefix compression | 前缀压缩 | 08 |
| deduplication | 去重 | 08 |
| suffix truncation | 后缀截断 | 08 |
| pointer swizzling | 指针混写（swizzling） | 08 |
| bulk insert | 批量插入 | 08 |
| early materialization | 提前物化 | 11 |
| priority queue | 优先队列 | 11 |
| two-way merge sort | 两路归并排序 | 11 |
| double buffering | 双缓冲 | 11 |
| code specialization | 代码特化 | 11 |
| key normalization | 键归一化 | 11 |
| prefix key scan | 前缀键扫描 | 11 |
| external hashing aggregate | 外部哈希聚合 | 11 |
| ReHash | 重哈希（ReHash） | 11 |
| worker | 工作者 | 10 |
| critical section | 临界区 | 10 |
| mutex | 互斥锁 | 10 |
| spin latch | 自旋闩锁 | 10 |
| test-and-set (TAS) | 测试并设置（TAS） | 10 |
| compare-and-swap (CAS) | 比较并交换（CAS） | 10 |
| atomic instruction | 原子指令 | 10 |
| reader-writer latch | 读写闩锁 | 10 |
| futex | futex（快速用户态互斥锁，保留英文） | 10 |
| contention | 争用 | 10 |
| starvation | 饥饿 | 10 |
| latch-free | 无闩锁 | 10 |
| exclusive / shared latch | 排他 / 共享闩锁 | 10 |
| no-wait mode | 「不等待」（no-wait）模式 | 10 |
| normalization theory | 规范化理论 | 12 |
| equijoin | 等值连接 | 12 |
| worst-case optimal join | 最坏情况最优连接 | 12 |
| outer table / inner table | 外表 / 内表 | 12 |
| base table | 基表 | 12 |
| natural join | 自然连接 | 12 |
| cross product | 叉积 | 12 |
| sideways information passing | 旁路信息传递 | 12 |
| recursive partitioning | 递归分区 | 12 |
| Grace hash join / partitioned hash join | Grace 哈希连接 / 分区哈希连接 | 12 |
| hybrid hash join | 混合哈希连接 | 12 |
| processing model | 处理模型 | 13 |
| control flow / data flow | 控制流 / 数据流 | 13 |
| top-to-bottom (pull) / bottom-to-top (push) | 从上到下（拉取）/ 从下到上（推送） | 13 |
| multi-index scan | 多索引扫描 | 13 |
| buffer pool bypass | 缓冲池旁路 | 13 |
| heap clustering | 堆聚簇 | 13 |
| result caching / materialized view | 结果缓存 / 物化视图 | 13 |
| approximate query | 近似查询 | 13 |
| lossy / lossless data skipping | 有损 / 无损数据跳过 | 13 |
| zone map | Zone Map（区域映射） | 13 |
| modification query | 修改查询 | 13 |
| Halloween Problem | 万圣节问题 | 13 |
| expression tree | 表达式树 | 13 |
| context handle | 上下文句柄 | 13 |
| constant folding | 常量折叠 | 13 |
| subexpression elimination | 子表达式消除 | 13 |
| set membership query | 集合成员查询 | 09 |
| false positive / false negative | 假阳性 / 假阴性 | 09 |
| counting Bloom filter | 计数布隆过滤器 | 09 |
| cuckoo filter | 布谷鸟过滤器 | 09 |
| fingerprint | 指纹 | 09 |
| succinct range filter | 简洁范围过滤器 | 09 |
| locality of reference | 引用局部性 | 09 |
| span (trie) | 跨度 | 09 |
| horizontal / vertical compression | 水平压缩 / 垂直压缩 | 09 |
| keyword search | 关键词搜索 | 09 |
| term | 词项 | 09 |
| posting list | 倒排列表（posting list） | 09 |
| finite state transducer | 有限状态转换器 | 09 |
| Generalized Inverted Index (GIN) | 通用倒排索引 | 09 |
| pending list | 待处理列表（pending list） | 09 |
| pre-aggregation | 预聚合 | 09 |
| tokenizer | 分词器 | 09 |
| n-gram | n-gram（保留英文） | 09 |
| vector index | 向量索引 | 09 |
| centroid | 质心 | 09 |
| quantization | 量化 | 09 |
| partial index | 部分索引 | 09 |
| index include columns | 索引包含列 | 09 |
| index-only query | 仅索引查询 | 09 |
| process model | 进程模型 | 14 |
| process / thread per worker | 每工作者一进程 / 一线程 | 14 |
| dispatcher | 分发器 | 14 |
| embedded DBMS | 嵌入式 DBMS | 14 |
| interconnect | 互连网络 | 14 |
| inter-query / intra-query parallelism | 查询间并行 / 查询内并行 | 14 |
| intra-operator parallelism (horizontal) | 算子内并行（水平） | 14 |
| inter-operator parallelism (vertical) | 算子间并行（垂直） | 14 |
| bushy parallelism | 茂密并行 | 14 |
| plan fragment | 计划片段 | 14 |
| exchange operator | 交换算子 | 14 |
| gather / distribute / repartition | 收集 / 分发 / 重分区（exchange 算子类型） | 14 |
| pipelined parallelism | 流水线并行 | 14 |
| stream processing system | 流处理系统 | 14 |
| producer/consumer paradigm | 生产者/消费者范式 | 14 |
| I/O parallelism | I/O 并行 | 14 |
| multi-disk parallelism | 多磁盘并行 | 14 |
| database partitioning | 数据库分区 | 14 |
| logical partitioning | 逻辑分区 | 14 |
| storage appliance | 存储一体机 | 14 |
| query rewriting | 查询重写 | 15 |
| projection pushdown | 投影下推 | 15 |
| access path | 访问路径 | 15 |
| selection cardinality | 选择基数 | 15 |
| data uniformity | 数据均匀性 | 15 |
| sargable (Search Argument Able) | sargable（保留英文，可用作搜索参数） | 15 |
| wall-clock time | 墙钟时间 | 15 |
| generative / bottom-up optimizer | 生成式 / 自底向上 | 15 |
| transformation / top-down optimizer | 变换式 / 自顶向下 | 15 |
| left-deep tree | 左深树 | 15 |
| memoization | 记忆化 | 15 |
| binder | 绑定器（binder） | 15 |
| system catalog | 系统目录 | 15 |
| de-correlate / flatten (subquery) | 去关联 / 展平（子查询） | 15 |
| expression rewriting | 表达式重写 | 15 |
| impossible predicate | 不可能谓词 | 15 |
| merging predicates | 合并谓词 | 15 |
| transformation rule / implementation rule | 变换规则 / 实现规则 | 16 |
| enforcer | 强制算子（enforcer） | 16 |
| equi-width / equi-depth / end-biased histogram | 等宽 / 等深 / 端偏置直方图 | 16 |
| sketch | 概要（sketch） | 16 |
| sampling | 采样 | 16 |
| heavy hitter | 高频项（heavy hitter） | 16 |
| containment principle | 包含原则 | 16 |
| correlated attributes | 相关属性 | 16 |
| execution schedule | 执行调度 | 17 |
| serial schedule | 串行调度 | 17 |
| serializable schedule | 可串行化调度 | 17 |
| equivalent schedules | 等价调度 | 17 |
| conflict equivalent | 冲突等价 | 17 |
| view equivalent | 视图等价 | 17 |
| dependency graph (precedence graph) | 依赖图（优先图） | 17 |
| integrity constraint | 完整性约束 | 17 |
| temporary / permanent inconsistency | 暂时不一致 / 永久不一致 | 17 |
| pessimistic / optimistic (concurrency control) | 悲观 / 乐观（并发控制） | 17 |
| torn update | 撕裂更新 | 17 |
| lock manager | 锁管理器 | 18 |
| lock table | 锁表 | 18 |
| precedence graph | 优先图 | 18 |
| Strong Strict 2PL | 强严格 2PL | 18 |
| Rigorous 2PL | 刚性 2PL（保留英文） | 18 |
| victim (transaction) | 牺牲者（事务） | 18 |
| savepoint | 保存点 | 18 |
| lock hierarchy | 锁层次 | 18 |
| Intention-Shared (IS) / Intention-Exclusive (IX) / Shared+Intention-Exclusive (SIX) | 意向共享（IS）/ 意向排他（IX）/ 共享+意向排他（SIX） | 18 |
| read-modify-write | 读-改-写 | 18 |
| private workspace | 私有工作区 | 19 |
| read set / write set | 读集合 / 写集合 | 19 |
| forward / backward validation | 前向验证 / 后向验证 | 19 |
| predicate locking | 谓词锁 | 19 |
| precision locking | 精确锁 | 19 |
| index locking | 索引锁 | 19 |
| key-value lock | 键值锁 | 19 |
| gap lock | 间隙锁 | 19 |
| key-range lock | 键范围锁 | 19 |
| hierarchical locking | 层次锁 | 19 |
| anomaly | 异常 | 19 |
| secondary index | 二级索引 | 20 |
| time-travel query / storage | 时间旅行查询 / 存储 | 20 |
| delta storage | 差分存储 | 20 |
| oldest-to-newest (O2N) / newest-to-oldest (N2O) | 从旧到新（O2N）/ 从新到旧（N2O） | 20 |
| background vacuuming | 后台清理 | 20 |
| cooperative cleaning | 协作清理 | 20 |
| indirection layer | 间接层 | 20 |
| logical pointer / physical pointer | 逻辑指针 / 物理指针 | 20 |
| first writer wins | 先写者胜 | 20 |
| write-write conflict | 写-写冲突 | 20 |
| deleted flag | 删除标志 | 20 |
| tombstone tuple | 墓碑元组 | 20 |
| transaction status table | 事务状态表 | 20 |
| versioned storage | 版本化存储 | 20 |
| MVCC duplicate key problem | MVCC 重复键问题 | 20 |
| copy-on-write | 写时复制 | 21 |
| journal file | journal 文件（回滚日志文件，保留英文） | 21 |
| stable storage | 稳定存储 | 21 |
| Change Data Capture (CDC) | 变更数据捕获（CDC） | 21 |
| physical / logical / physiological logging | 物理 / 逻辑 / 物理逻辑日志 | 21 |
| log pruning | 日志修剪 | 21 |
| blocking checkpoint | 阻塞式检查点 | 21 |
| crash recovery | 故障恢复 | 22 |
| Active Transaction Table (ATT) | 活跃事务表（ATT） | 22 |
| Dirty Page Table (DPT) | 脏页表（DPT） | 22 |
| MasterRecord | 主记录（MasterRecord，保留英文） | 22 |
| pageLSN / flushedLSN / recLSN / lastLSN / prevLSN / undoNextLSN | 保留英文（LSN 字段名） | 22 |
| non-fuzzy checkpoint | 非模糊检查点 | 22 |
| repeating history | 重复历史 | 22 |
| shared everything | 共享一切 | 23 |
| fault tolerance | 容错 | 23 |
| scalability | 可扩展性 | 23 |
| data transparency | 数据透明性 | 23 |
| data lake | 数据湖 | 23 |
| serverless | 无服务器（serverless） | 23 |
| naive data partitioning | 朴素数据分区 | 23 |
| vertical / horizontal partitioning | 垂直分区 / 水平分区 | 23 |
| partitioning key | 分区键 | 23 |
| physical partitioning | 物理分区 | 23 |
| rendezvous hashing (Highest-Random Weight) | 会合哈希（最高随机权重哈希） | 23 |
| replication factor | 复制因子 | 23 |
| single-node / distributed transaction | 单节点事务 / 分布式事务 | 23 |
| centralized / decentralized coordinator | 中心化 / 去中心化协调者 | 23 |
| middleware | 中间件 | 23 |
| leader node | 领导者节点 | 23 |
| federated database | 联邦数据库 | 23 |
| connector | 连接器 | 23 |
| atomic commit protocol | 原子提交协议 | 24 |
| Resource Manager (RM) | 资源管理器（RM） | 24 |
| liveness | 活性 | 24 |
| blocking protocol | 阻塞式协议 | 24 |
| proposer / acceptor | 提议者 / 接受者（Paxos 角色） | 24 |
| Multi-Paxos | Multi-Paxos（协议名，保留英文） | 24 |
| logical timestamp | 逻辑时间戳 | 24 |
| exponential backoff | 指数退避 | 24 |
| dueling proposers | 提议者对决 | 24 |
| Early Prepare Voting | 提前准备投票 | 24 |
| Early Acknowledgement after Prepare | 准备后提前确认 | 24 |
| CAP Theorem / PACELC Theorem | CAP 定理 / PACELC 定理 | 24 |
| linearizability | 线性一致性 | 24 |
| availability | 可用性 | 24 |
| partition tolerance | 分区容错性 | 24 |
| broadcast join | 广播连接 | 24 |
| shuffle join / shuffle operator | 洗牌连接 / 洗牌算子 | 24 |
| semi-join filter | 半连接过滤器 | 24 |
