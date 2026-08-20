# 第 01 讲：关系模型与关系代数（Relational Model & Algebra）

> 译自 notes/01-relationalmodel.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md

## 1 数据库（Databases）

*数据库*（database）是相互关联的数据的有组织集合，它对真实世界的某个方面建模（例如为班级里的学生或一家数字音乐商店建模）。数据库是大多数计算机应用的核心组件。计算机科学本质上就是接收一些输入、执行一些操作、然后产出输出，从宏观层面看这同样可以视为一个数据库。

人们常把「数据库」（databases）与「数据库管理系统」（database management systems，例如 MySQL、Oracle、MongoDB、Snowflake）混为一谈。数据库管理系统（DBMS）是管理数据库的软件。在诸多职责之中，DBMS 负责向数据库插入、删除以及检索数据。

## 2 平面文件稻草人方案（Flat File Strawman）

设想我们要为一个类似 Spotify 的音乐商店存储数据。我们想保存艺术家的信息，以及这些艺术家发行过哪些专辑。这个数据库包含两个实体（entity）：艺术家（Artists）实体和专辑（Albums）实体。

我们选择把数据库的记录存成由 DBMS 管理的逗号分隔值（comma-separated value，csv）文件，每个实体各自存放在自己的文件里（即 `artists.csv` 和 `albums.csv`）。

在这个例子中，每个艺术家都有 `name`、`year` 和 `country` 属性（attribute）；专辑则有 `name`、`artist` 和 `year` 属性。

下面是一个存放艺术家信息的示例 CSV 文件，其模式（schema）为 (name, year, country)：

```csv
"Wu-Tang Clan", 1992, "USA"
"Notorious BIG", 1992, "USA"
"GZA", 1990, "USA"
```

应用程序每次想要读取或更新任何记录时，都必须解析这些文件。举个例子，如果我们想查出 GZA 单飞的年份，就需要类似下面这样的程序来打开文件、读取内容，然后逐行解析并检查艺术家名字是否匹配。

```python
for line in file.readlines():
    record = parse(line)
    if record[0] == "GZA" :
        print(int(record[1]))
```

### 平面文件的问题（Issues with Flat Files）

把平面文件（flat file）当作数据库使用存在若干问题。下面是一些值得思考的问题：

- **数据完整性（Data Integrity）**：我们如何确保每条专辑记录里的艺术家都是同一个？如果有人把专辑年份覆盖成一个非法字符串怎么办？如果一张专辑有多位艺术家怎么办？如果我们删除了一个仍拥有专辑的艺术家，会发生什么？
- **实现（Implementation）**：你要如何找到某一条特定记录？如果我们现在想新建一个使用同一数据库的应用怎么办？如果那个应用运行在另一台机器上怎么办？如果两个线程试图同时写同一个文件怎么办？
- **持久性（Durability）**：如果机器在程序更新记录的过程中崩溃怎么办？如果我们想把数据库复制（replicate）到多台机器上以实现高可用怎么办？有些数据库系统默认就会牺牲安全性与持久性，以便让数据库操作显得更快。

## 3 数据库管理系统（Database Management System）

**DBMS** 是允许应用程序在数据库中存储和分析信息的软件。

通用 DBMS 的设计目标是：依照某种*数据模型*（data model），支持数据库的定义、创建、查询、更新与管理。

**数据模型（data model）**是用于描述数据库中数据的一组概念。一些例子包括：

- **关系（Relational）**（最常见）
- **NoSQL**（键值、文档、图）
- **数组 / 矩阵 / 向量（Array / Matrix / Vector）**（面向机器学习）

**模式（schema）**是用给定数据模型对某个具体数据集合的描述。它定义了数据模型下数据的结构。没有它，你手里就只是一堆毫无意义的随机比特。

### 常见数据模型（Common Data Models）

- 关系（Relational）：大多数 DBMS
- 键值（Key/Value）：简单应用 / 缓存
- 图（Graph）：NoSQL
- 文档 / XML / 对象（Document/XML/Object）：NoSQL
- 宽列 / 列族（Wide-Column/Column-family）：NoSQL
- 数组 / 矩阵 / 向量（Array / Matrix / Vector）：机器学习 / 科学计算
- 层次（Hierarchical）：已过时 / 遗留 / 罕见
- 网状（Network）：已过时 / 遗留 / 罕见
- 多值（Multi-Value）：已过时 / 遗留 / 罕见

### 早期 DBMS（Early DBMSs）

20 世纪 60 年代末，早期的 DBMS 要求开发者用过程式代码（例如 IDS、IMS、CODASYL）编写查询。开发者必须根据数据库当前的内容来选择访问路径（access path）和执行顺序。因此，一旦数据发生变化，开发者就必须重写查询代码。

而编写查询看上去就像手工编写循环去遍历数据结构（例如，用一个嵌套循环遍历艺术家和专辑来寻找匹配）。你必须显式告诉系统如何在数据中导航，比如遍历的顺序。关于数据库的某些假设（例如数据规模）今天可能成立，但会随时间改变。由于执行计划是硬编码的，随着数据的增长或变化，查询可能变得低效甚至失效。

## 4 关系模型（Relational Model）

20 世纪 60 年代末，IBM Research 的 Ted Codd 注意到，人们每次想改动物理层时都要重写 DBMS。1969 年，他提出了关系模型（relational model），作为这一问题的潜在解决方案。

关系数据模型定义了三个概念：

- **结构（Structure）**：关系及其内容的定义，与其物理表示无关。每个关系都有一组属性，每个属性都有一个取值的域（domain）。
- **完整性（Integrity）**：确保数据库的内容满足特定约束（constraint）。约束的一个例子是：人的年龄不能是负数。
- **操纵（Manipulation）**：通过关系（集合）访问和修改数据库内容的声明式 API。程序员只需说明想要的结果；数据库系统会自行决定最高效的查询计划去执行。

关系模型提供了数据独立性（data independence），把用户 / 应用与底层的数据表示隔离开。用户只需关心高层的应用逻辑；DBMS 会根据运行环境、数据库内容和负载（workload）来优化数据布局，并在这些因素变化时重新优化。因此，物理数据的变化不会破坏应用程序。

***关系***（relation）是一个无序集合，包含表示实体的各属性之间的联系。由于这些联系是无序的，DBMS 可以按它想要的任意方式存储它们，从而留出优化空间。*只要主键（primary key）不同，一个关系中可以出现重复 / 雷同的元素。*

***元组***（tuple）是关系中属性值的集合（这些取值也称为它的*域*（domain））。过去，值必须是原子的或标量的，但如今值也可以是列表或嵌套的数据结构。每个属性都可以取一个特殊值 NULL，它表示对于给定元组该属性未定义。

具有 n 个属性的关系称为 *n 元关系*（n-ary relation）。本课程中我们会交替使用*关系*（relation）与*表*（table）两个词。一个 n 元关系等价于一张有 n 列的表。

关系的*主键*（primary key）唯一标识表中的单个元组。如果你没有定义主键，一些 DBMS 会自动创建一个内部主键。它可以借助标识列（identity column）自动生成唯一的主键。

*外键*（foreign key）规定一个关系中的属性映射到另一个关系中的元组。通常，外键会指向 / 等于另一张表中的主键。

***约束***（constraint）是用户定义的、数据库的*任何*实例都必须满足的条件。唯一键约束与引用（外键）约束最为常见。另一个常见的约束例子是禁止某一列取 NULL 值。

## 5 数据操纵语言（Data Manipulation Languages，DMLs）

DML 指 DBMS 向应用程序暴露的、用于在数据库中存储和检索信息的 API。操纵数据库的语言分为两类：

- **过程式（Procedural）**：查询指明 DBMS 为求得所需结果而应当采用的（高层）执行策略，基于集合 / 多重集（sets / bags）进行。例如，用一个 `for` 循环扫描所有记录并统计有多少条，来得到表中的记录数。
- **非过程式（声明式）（Non-Procedural (Declarative)）**：查询只指明想要*什么*（what）数据，而不指明*如何*（how）找到它。例如，我们可以用 SQL 的 `SELECT COUNT(*) FROM artist` 来统计表中有多少条记录。

## 6 关系代数（Relational Algebra）

*关系代数*（Relational Algebra）是一组用于检索和操纵关系中元组的基本运算。每个算子（operator）接受一个或多个关系作为输入，并输出一个新的关系。要编写查询，我们可以把这些算子「串联」（chain）起来。

### 选择（Select）

选择接受一个关系，输出该关系中满足选择谓词（predicate）的元组构成的子集。谓词起到过滤器的作用，我们还可以用合取（conjunction）与析取（disjunction）来组合多个谓词。

语法：`σ_{predicate}(R)`。

示例：`σ_{a_id='a2'}(R)`

SQL：`SELECT * FROM R WHERE a_id = 'a2'`

### 投影（Projection）

投影接受一个关系，输出一个其元组只包含指定属性的关系。你可以重排输入关系中属性的顺序，也可以对属性值进行加工。

语法：`π_{A1,A2,...,An}(R)`。

示例：`π_{b_id-100, a_id}(σ_{a_id='a2'}(R))`

SQL：`SELECT b_id-100, a_id FROM R WHERE a_id = 'a2'`

### 并（Union）

并接受两个关系，输出一个关系，其中包含至少出现在其中一个输入关系里的所有元组。注意：两个输入关系必须具有完全相同的属性。

语法：`(R ∪ S)`。

SQL：`(SELECT * FROM R) UNION ALL (SELECT * FROM S)`

### 交（Intersection）

交接受两个关系，输出一个关系，其中包含同时出现在两个输入关系里的所有元组。注意：两个输入关系必须具有完全相同的属性。

语法：`(R ∩ S)`。

SQL：`(SELECT * FROM R) INTERSECT (SELECT * FROM S)`

### 差（Difference）

差接受两个关系，输出一个关系，其中包含出现在第一个关系、但不出现在第二个关系里的所有元组。注意：两个输入关系必须具有完全相同的属性。

语法：`(R − S)`。

SQL：`(SELECT * FROM R) EXCEPT (SELECT * FROM S)`

### 积（Product）

积接受两个关系，输出一个关系，其中包含来自两个输入关系的元组的所有可能组合。

语法：`(R × S)`。

SQL：`(SELECT * FROM R) CROSS JOIN (SELECT * FROM S)`，或直接写 `SELECT * FROM R, S`

### 连接（Join）

连接接受两个关系，输出一个关系，其中包含所有这样的元组：它由两个元组组合而成，并且对于两个关系共有的每个属性，这两个元组在该属性上的取值相同。

语法：`(R ⋈ S)`。

SQL：`SELECT * FROM R JOIN S USING (ATTRIBUTE1, ATTRIBUTE2...)`

### 观察（Observation）

关系代数定义了检索和操纵关系中元组的基本运算，它同时也定义了计算一个查询的各高层步骤的先后顺序。

例如，`σ_{b_id=102}(R ⋈ S)` 表示先连接 R 和 S，再对结果做选择 / 过滤；而 `(R ⋈ (σ_{b_id=102}(S)))` 则会先在 S 上做选择，然后把选择的结果与 R 连接。

这两个表达式总会产生相同的答案。然而，如果 S 有 10 亿个元组，而 S 中只有 1 个元组满足 b_id=102，那么 `(R ⋈ (σ_{b_id=102}(S)))` 会比 `σ_{b_id=102}(R ⋈ S)` 快得多。如果你用的是 Pandas 或别的过程式 DML，你要怎么知道这一点？

更好的做法是陈述你想要的高层结果（取出 R 和 S 中 b_id 等于 102 的连接元组），让 DBMS 自己决定计算该查询应当采取的步骤。

在 SQL（一种声明式语言）中，我们只表达想要计算什么，而**不**指明如何计算出结果。DBMS 负责（通过查询优化，Query Optimization）找出执行查询的最佳策略。这一强大的抽象使 SQL 成为在关系型 DBMS 上编写查询的事实标准——DBMS 的用户无需了解任何内部实现，就能以最高效的方式查询数据库。

## 7 其他数据模型（Other Data Models）

### 文档数据模型（Document Data Model）

文档数据模型是记录文档（document）的集合，每个文档包含一个由命名字段 / 值对构成的层次结构。

字段的值可以是标量类型、值的数组，或指向另一个文档的指针。

现代实现使用 JSON；较老的系统使用 XML 或自定义的对象表示。

文档模型有一些适用场景，但仍会遇到平面文件稻草人示例中讨论过的许多问题。

### 向量数据模型（Vector Data Model）

向量数据模型表示用于最近邻搜索（nearest-neighbor search，精确或近似）的一维数组。

向量数据库一般用于在嵌入（embedding）上做语义搜索——这些嵌入由机器学习训练的 Transformer 模型（想想 ChatGPT）生成——并与现代机器学习工具和 API（例如 LangChain、OpenAI）原生集成。这些系统的核心是使用专门的索引来快速执行最近邻（NN）搜索。

最近，许多关系型 DBMS 已经推出向量索引功能或扩展（`pgvector`），使得在关系模型内部也能进行 NN 搜索。
