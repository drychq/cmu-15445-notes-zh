# 第 02 讲：现代 SQL（Modern SQL）

> 译自 notes/02-modernsql.pdf（15-445/645 Database Systems, Fall 2025）· 术语表见 ../_meta/GLOSSARY.md

## 1 SQL 历史（SQL History）

SQL 是面向关系数据库的声明式（declarative）查询语言。与命令式（imperative）语言相对，在声明式语言中，程序员 / 用户只需声明需要做什么，而无需说明这些操作应当如何完成（例如“连接这两张表”）。SQL 最初于 20 世纪 70 年代作为 IBM **System R** 项目的一部分被开发出来。IBM 最初称它为 “SEQUEL”（Structured English Query Language，结构化英语查询语言），20 世纪 80 年代更名为 “SQL”（Structured Query Language，结构化查询语言）。

尽管 SQL 是一门古老的语言，它至今仍在积极更新，每隔几年就会加入新特性。SQL 标准各个新版本随之发布的部分重大更新如下：

- **SQL:1999** 正则表达式（Regular Expressions）、触发器（Triggers）
- **SQL:2003** XML、窗口（Windows）、序列（Sequences）
- **SQL:2008** 截断（Truncation）、高级排序（Fancy Sorting）
- **SQL:2011** 时态数据库（Temporal DBs）、流水线式 DML（Pipelined DML）
- **SQL:2016** JSON、多态表（Polymorphic tables）
- **SQL:2023** 属性图查询（Property Graph Queries）、多维数组（Multi-Dimensional Arrays）

一个系统要宣称自己支持 SQL，所需支持的最低语言语法是 SQL-92。各厂商对标准的遵循程度不一，并且存在许多私有扩展。

## 2 关系语言（Relational Languages）

该语言由不同类别的命令组成：

1. **数据操纵语言（Data Manipulation Language，DML）**：`SELECT`、`INSERT`、`UPDATE` 和 `DELETE` 语句。
2. **数据定义语言（Data Definition Language，DDL）**：表、索引、视图及其他对象的模式（schema）定义。
3. **数据控制语言（Data Control Language，DCL）**：安全与访问控制。
4. 此外还包括视图定义、完整性约束与引用约束，以及事务。

关系代数（relational algebra，即 SQL 所基于的代数）使用**集合（set）**（不允许重复元素的无序容器）。而 SQL 基于**多重集（bag）**（允许重复元素的无序容器），以省去默认去重的额外工作。重复元素仍可以通过 `DISTINCT` 关键字等特性去除。

## 3 示例数据库（Example Database）

以下是我们将在示例中使用的数据库模式：

```sql
CREATE TABLE student (
  sid   INT PRIMARY KEY,
  name  VARCHAR(16),
  login VARCHAR(32) UNIQUE,
  age   SMALLINT,
  gpa   FLOAT
);

CREATE TABLE course (
  cid  VARCHAR(32) PRIMARY KEY,
  name VARCHAR(32) NOT NULL
);

CREATE TABLE enrolled (
  sid   INT REFERENCES student (sid),
  cid   VARCHAR(32) REFERENCES course (cid),
  grade CHAR(1)
);
```

**图 1**：本讲使用的示例数据库

## 4 聚合（Aggregates）

聚合函数（aggregation function）接收一个元组的多重集（bag）作为输入，然后产生单个标量值作为输出。聚合函数（几乎）只能用在 `SELECT` 输出列表中。

- `AVG(COL)`：`COL` 中所有值的平均值
- `MIN(COL)`：`COL` 中的最小值
- `MAX(COL)`：`COL` 中的最大值
- `SUM(COL)`：`COL` 中所有值的总和
- `COUNT(COL)`：关系中元组的数量

示例：*统计拥有 ‘@cs’ login 的学生人数。*

以下三个查询是等价的：

```sql
SELECT COUNT(*) FROM student WHERE login LIKE '%@cs';
```

```sql
SELECT COUNT(login) FROM student WHERE login LIKE '%@cs';
```

```sql
SELECT COUNT(1) FROM student WHERE login LIKE '%@cs';
```

一些聚合函数（如 `COUNT`、`SUM`、`AVG`）支持 `DISTINCT` 关键字：

示例：*统计拥有 ‘@cs’ login 的**不同（unique）**学生人数及其平均 GPA。*

```sql
SELECT COUNT(DISTINCT login)
  FROM student WHERE login LIKE '%@cs';
```

单条 `SELECT` 语句中可以包含多个聚合：

示例：*统计拥有 ‘@cs’ login 的学生人数**及其平均 GPA**。*

```sql
SELECT AVG(gpa), COUNT(sid)
  FROM student WHERE login LIKE '%@cs';
```

聚合之外其他列的输出是未定义的（下面的 `e.cid` 即是未定义的）。

示例：*求每门课程中学生的平均 GPA。*

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e JOIN student AS s
    ON e.sid = s.sid;
```

大多数现实中的数据库系统在这种情况下会报错，但 SQLite 等一些系统会挑选一个任意值，从而允许这种写法。`SQL:2023` 标准现在支持 `ANY_VALUE` 聚合函数，其作用与此相同。

示例：*求每门课程中学生的平均 GPA。*

```sql
SELECT AVG(s.gpa), ANY_VALUE(e.cid)
  FROM enrolled AS e JOIN student AS s
    ON e.sid = s.sid;
```

`SELECT` 输出子句中的非聚合值必须出现在 `GROUP BY` 子句中。它会依据该值对元组进行划分，并为每个子集计算聚合。这样一来，每个分组都会有一个规范的（canonical）值。

示例：*求每门课程中学生的平均 GPA。*

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e JOIN student AS s
 WHERE e.sid = s.sid
 GROUP BY e.cid;
```

*分组集（Grouping sets）*可以在单个查询中指定多种分组方式，而无需对多个查询做 `UNION`。这样 DBMS 只需要扫描一遍数据，而不是多遍。

示例：*按课程和成绩统计学生数、按课程统计学生数，并统计学生总数。*

```sql
SELECT c.name AS c_name, e.grade,
       COUNT(*) AS num_students
  FROM enrolled AS e
  JOIN course AS c ON e.cid = c.cid
  GROUP BY GROUPING SETS (
   (c.name, e.grade),
   (c.name),
   (),
);
```

`HAVING` 子句基于聚合计算的结果过滤输出（即过滤掉的是分组，而 `WHERE` 子句过滤的是行）。这使得 `HAVING` 表现得就像作用于 `GROUP BY` 的一个 `WHERE` 子句。

示例：*求学生平均 GPA 大于 3.9 的课程集合。*

```sql
SELECT AVG(s.gpa) AS avg_gpa, e.cid
  FROM enrolled AS e, student AS s
 WHERE e.sid = s.sid
 GROUP BY e.cid
HAVING avg_gpa > 3.9;
```

**注意（Note）**：本例使用了一种历史遗留的隐式连接（implicit join）语法（此处 DBMS 可以推断出需要一次连接来处理 `WHERE` 子句）。你在自己的查询中应当始终写出显式连接。

上面的查询语法得到了许多主流数据库系统的支持，但并不符合 SQL 标准。要让该查询符合标准，我们必须在 `HAVING` 子句体中重复使用 `AVG(S.GPA)`。

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e, student AS s
 WHERE e.sid = s.sid
 GROUP BY e.cid
HAVING AVG(s.gpa) > 3.9;
```

## 5 字符串操作（String Operations）

SQL 标准规定字符串是**大小写敏感的（case sensitive）**，并且**只能使用单引号（single-quotes only）**。现实中的系统在这两点上的宽松程度各不相同（例如 MySQL）。

存在一批用于操作字符串的函数，可以用在查询的任何部分。

**模式匹配（Pattern Matching）**：`LIKE` 关键字用于谓词中的字符串匹配。

- `%` 匹配任意子串（包括空串）。
- `_` 匹配任意单个字符。

`SIMILAR TO` 支持正则表达式匹配，但并非所有系统都支持它，许多系统转而使用自家的语法。

**字符串函数（String Functions）**：SQL-92 定义了字符串函数。许多数据库系统还在标准之外实现了其他函数。标准字符串函数的例子包括 `SUBSTRING(S, B, E)` 和 `UPPER(S)`。

**拼接（Concatenation）**：两个竖线（`||`）可以把两个或更多字符串拼接成一个字符串（不过不同系统可能使用不同的符号）。

## 6 日期与时间（Date and Time）

数据库通常需要记录日期和时间，因此 SQL 支持操作 `DATE` 和 `TIME` 属性的运算。它们既可以用作输出，也可以用作谓词。

日期与时间操作的具体语法在不同系统之间差异极大。

## 7 输出重定向（Output Redirection）

除了让查询结果返回给客户端（例如终端），你还可以让 DBMS 把结果存入另一张表，之后就可以在后续查询中访问这些数据。

- **新表（New Table）**：把查询的输出存入一张新的（永久）表。

  ```sql
  SELECT DISTINCT cid INTO CourseIds FROM enrolled;
  ```

- **已有表（Existing Table）**：把查询的输出存入数据库中已存在的一张表。目标表必须具有相同数量、相同类型的列（译注：原文作 “as the target table”，疑为笔误，应指与查询输出一致），但输出查询中的列名不必匹配。

  ```sql
  INSERT INTO CourseIds (SELECT DISTINCT cid FROM enrolled);
  ```

## 8 输出控制（Output Control）

由于 SQL 的结果是无序的，我们必须使用 `ORDER BY` 子句来对元组施加排序：

```sql
SELECT sid, grade FROM enrolled WHERE cid = '15-721'
 ORDER BY grade;
```

默认排序顺序为升序（`ASC`）。我们可以手动指定 `DESC` 来反转顺序：

```sql
SELECT sid, grade FROM enrolled WHERE cid = '15-721'
 ORDER BY grade DESC;
```

我们可以使用多个 `ORDER BY` 子句来打破并列名次，或做更复杂的排序：

```sql
SELECT sid, grade FROM enrolled WHERE cid = '15-721'
 ORDER BY grade DESC, sid ASC;
```

我们也可以在 `ORDER BY` 子句中使用任意表达式：

```sql
SELECT sid FROM enrolled WHERE cid = '15-721'
 ORDER BY UPPER(grade) DESC, sid + 1 ASC;
```

默认情况下，DBMS 会返回查询产生的全部元组。许多系统提供了各自的语法来指定只取输出的前若干条结果，但常见的一种是 `LIMIT` 子句：

```sql
SELECT sid, name FROM student WHERE login LIKE '%@cs'
 LIMIT 10;
```

我们还可以提供一个偏移量（offset），以返回结果中的某个区间：

```sql
SELECT sid, name FROM student WHERE login LIKE '%@cs'
 LIMIT 20 OFFSET 10;
```

除非把 `ORDER BY` 子句和 `LIMIT` 一起使用，否则由于关系模型不施加任何顺序，DBMS 在每次调用该查询时都可能产生不同的结果元组。

SQL 还允许通过 `INTO` 关键字把查询结果存入另一张表（有些系统甚至允许用 `INTO TEMPORARY` 重定向到临时表）。

## 9 窗口函数（Window Functions）

窗口函数（window function）在一组相关的元组上执行“滑动”计算。窗口函数与聚合类似，但元组不会被折叠成单个输出元组。

窗口函数的概念性执行过程可以想象成如下（*注意并非所有窗口函数都会这样运作*）：

1. 对表进行分区
2. 对每个分区排序（如果有 `ORDER BY` 子句）
3. 为每条记录创建一个横跨多条记录的窗口
4. 最后为每个窗口计算输出

**函数（Functions）**：窗口函数可以是我们上面讨论过的任意聚合函数。此外还有一些专门的窗口函数：

1. `ROW_NUMBER`：当前行的编号。
2. `RANK`：当前行的**排序**位置。

**分组（Grouping）**：`OVER` 子句指定在计算窗口函数时如何把元组归到一组。用 `PARTITION BY` 指定分组。

```sql
SELECT cid, sid, ROW_NUMBER() OVER (PARTITION BY cid)
  FROM enrolled ORDER BY cid;
```

我们也可以在 `OVER` 内部放一个 `ORDER BY`，以保证即使数据库内部发生变化，结果也具有确定性的顺序。

```sql
SELECT *, ROW_NUMBER() OVER (ORDER BY cid)
  FROM enrolled ORDER BY cid;
```

**重要（IMPORTANT）**：DBMS 在窗口函数排序之后才计算 `RANK`，而 `ROW_NUMBER` 是在排序之前计算的。

示例：*找出每门课程中成绩**第二**高的学生。*

```sql
SELECT * FROM (
  SELECT *, RANK() OVER (PARTITION BY cid
           ORDER BY grade ASC) AS rank
    FROM enrolled) AS ranking
WHERE ranking.rank = 2;
```

*注意，我们按 `ASC` 排序，是因为成绩是 A、B、C 而不是数字成绩。*

## 10 嵌套查询（Nested Queries）

嵌套查询（nested queries）在查询内部调用其他查询，以便在单个查询中执行更复杂的逻辑。嵌套查询往往很难优化。

外层查询的作用域会被包含进内层查询中（即内层查询可以访问外层查询的属性），反过来则不行。

内层查询几乎可以出现在查询的任何部分：

1. `SELECT` 输出目标：

   ```sql
   SELECT (SELECT 1) AS one FROM student;
   ```

2. `FROM` 子句：

   ```sql
   SELECT name
     FROM student AS s, (SELECT sid FROM enrolled) AS e
     WHERE s.sid = e.sid;
   ```

3. `WHERE` 子句：

   ```sql
   SELECT name FROM student
    WHERE sid IN ( SELECT sid FROM enrolled );
   ```

示例：*获取选修了 ‘15-445’ 的学生姓名。*

```sql
SELECT name FROM student
 WHERE sid IN (
    SELECT sid FROM enrolled
    WHERE cid = '15-445'
 );
```

注意，`sid` 依其在查询中出现的位置不同而具有不同的作用域。

示例：*找出至少选修了一门课程的学生中 id 最大的那条学生记录。*

```sql
SELECT student.sid, name
  FROM student
  JOIN (SELECT MAX(sid) AS sid
         FROM enrolled) AS max_e
    ON student.sid = max_e.sid;
```

**嵌套查询结果表达式（Nested Query Results Expressions）**：

- `ALL`：子查询中的所有行都必须满足表达式。
- `ANY`：子查询中至少有一行满足表达式即可。
- `IN`：等价于 `=ANY()`。
- `EXISTS`：至少返回了一行。

示例：*找出没有任何学生选修的所有课程。*

```sql
SELECT * FROM course
  WHERE NOT EXISTS(
    SELECT * FROM enrolled
      WHERE course.cid = enrolled.cid
);
```

## 11 侧向连接（Lateral Joins）

`LATERAL` 算子允许一个嵌套查询引用位于它前面的其他嵌套查询中的属性。你可以把侧向连接想象成一个 `for` 循环：它允许你对表中的每个元组调用一次另一个查询。

示例：*计算每门课程的选课学生数与平均 GPA，并按选课人数降序排序。*

一旦我们取得了 `course` 的记录，就可以把这个查询想象成下面这样。对每门课程：

- 计算这门课程的选课学生数
- 计算这门课程选课学生的平均 GPA

```sql
SELECT * FROM course AS c
  LATERAL (SELECT COUNT(*) AS cnt FROM enrolled
    WHERE enrolled.cid = c.cid) AS t1,
  LATERAL (SELECT AVG(gpa) AS avg FROM student AS s
    JOIN enrolled AS e ON s.sid = e.sid
    WHERE e.cid = c.cid) AS t2;
```

## 12 公用表表达式（Common Table Expressions）

公用表表达式（Common Table Expressions，CTE）是编写更复杂查询时窗口或嵌套查询的一种替代方案。它提供了一种编写辅助语句、供更大的查询使用的方式。可以把 CTE 看作作用域局限于单个查询的一张临时表。

`WITH` 子句把内部查询的输出绑定到一张同名的临时表上。

示例：*生成一个名为 `cteName` 的 CTE，它包含单个元组，其唯一属性被设为 “1”；再从 `cteName` 中选出所有属性。*

```sql
WITH cteName AS (
    SELECT 1
)
SELECT * FROM cteName;
```

我们可以在 `AS` 之前把输出列绑定到名字上：

```sql
WITH cteName (col1, col2) AS (
    SELECT 1, 2
)
SELECT col1 + col2 FROM cteName;
```

单个查询中可以包含多个 CTE 声明：

```sql
WITH cte1 (col1) AS (SELECT 1), cte2 (col2) AS (SELECT 2)
SELECT * FROM cte1, cte2;
```

在 `WITH` 之后加上 `RECURSIVE` 关键字，可以让 CTE 引用自身，这使得在 SQL 查询中实现递归成为可能。借助递归 CTE，可以证明 SQL 是图灵完备的（Turing-complete），这意味着它与更通用的编程语言在计算表达能力上相当（姑且不论它用起来要繁琐一些）。

示例：*打印从 1 到 10 的数字序列。*

```sql
WITH RECURSIVE cteSource (counter) AS (
    ( SELECT 1 )
    UNION
    ( SELECT counter + 1 FROM cteSource
       WHERE counter < 10 )
)
SELECT * FROM cteSource;
```
