# ARC：一种自调优、低开销的替换缓存（ARC: A Self-Tuning, Low Overhead Replacement Cache）

> 译自 notes/arcfast.pdf（论文）· 术语表见 ../_meta/GLOSSARY.md

*USENIX File & Storage Technologies Conference (FAST), March 31, 2003, San Francisco, CA*

Nimrod Megiddo and Dharmendra S. Modha
*IBM Almaden Research Center, 650 Harry Road, San Jose, CA 95120*

## 摘要（Abstract）

我们研究页大小一致的按需调页（demand paging）场景下的缓存管理问题。我们提出一种新的缓存管理策略，即自适应替换缓存（Adaptive Replacement Cache，ARC），它具备多方面的优势。

面对不断演化和变化的访问模式，ARC 以*在线（online）*且*自调优（self-tuning）*的方式，*动态地、自适应地、持续地*在新近性（recency）与频率（frequency）两个成分之间取得平衡。ARC 策略使用一条学习规则（learning rule），自适应且持续地修正它对负载的假设。

ARC 策略是*经验上通用的（empirically universal）*：也就是说，它在经验上与某个*固定替换策略（fixed replacement policy）*表现相当——即便后者使用的是以离线方式挑选出的、针对具体负载的最优调优参数。因此，ARC 在各种负载和缓存大小下都表现一致地好，完全不需要任何针对负载的*先验（a priori）*知识或调优。而 LRU-2、2Q、LRFU、LIRS 等各种策略都需要用户自定义参数，且遗憾的是，没有任何一种参数取值能在不同负载和缓存大小下都表现一致地好。

ARC 策略实现简单，并且与 LRU 一样，每次请求的复杂度为常数。相比之下，LRU-2 和 LRFU 两种策略每次请求都需要对数于缓存大小的时间复杂度。

ARC 策略具备*抗扫描性（scan-resistant）*：它允许一次性的顺序请求直接穿过而不污染缓存。

在取自众多领域的 23 条真实轨迹（trace）上，ARC 在很宽的缓存大小范围内都比 LRU 带来可观的性能提升。例如，对一个类 SPC1 的合成基准测试，在 4GB 缓存下，LRU 的命中率为 9.19%，而 ARC 达到 20% 的命中率。

## I. 引言（Introduction）

> “因此我们不得不承认，有可能构造出一个存储器的层次结构，其中每一级的容量都比前一级更大，但访问速度也更慢。”

A. W. Burks、H. H. Goldstine、J. von Neumann，载于 *Preliminary Discussion of the Logical Design of Electronic Computing Instrument*，Part I, Vol. I，为 U.S. Army Ord. Dept. 准备的报告，1946 年 6 月 28 日。

### A. 问题（The Problem）

缓存（caching）是现代计算中最古老、最基础的隐喻之一。它被广泛用于存储系统（例如 IBM ESS 或 EMC Symmetrix）、数据库 [1]、Web 服务器 [2]、中间件 [3]、处理器 [4]、文件系统 [5]、磁盘驱动器 [6]、RAID 控制器 [7]、操作系统 [8]，以及数据压缩 [9]、列表更新（list updating）[10] 等各式各样的众多应用之中。缓存算法上的任何实质性进展都会影响整个现代计算栈。

考虑一个由两级存储构成的系统：*主存*（或称*缓存*）与*辅存（auxiliary）*。假定缓存比辅存显著更快，但也显著更昂贵。因此，缓存的容量通常只是辅存容量的一小部分。两级存储都以大小一致的单元进行管理，这种单元称为*页（page）*。我们假设缓存接收一条连续的页请求*流（stream of requests）*。我们假设*按需调页*场景：只有当某页被请求且尚不在缓存中时，才把它从辅存*调入（paged in）*缓存。特别地，按需调页排除了预取（pre-fetching）。当缓存已满时，要调入新页，必须先把某个已有页*调出（paged out）*。牺牲页（victim page）由缓存*替换策略（replacement policy）*选出。在按需调页模型下，替换策略是唯一值得关注的算法。衡量缓存替换策略最重要的指标是*命中率（hit rate）*——能够直接由主存服务的页所占的比例。*未命中率（miss rate）*则是必须从辅存调入缓存的页所占的比例。缓存替换策略的另一个重要指标是其开销（overhead），开销应当尽量低。

缓存管理问题就是设计一个替换策略，在实现该策略的计算开销与空间开销最小化这一重要实际约束之下，最大化在很长的轨迹上度量得到的命中率。

### B. 我们的贡献（Our Contributions）

本文的主题之一，是在审慎关注实现复杂度的同时，设计一个高命中率的替换策略。本文另一个同等重要的主题是：真实负载具有极大的丰富性和多样性，无法用一刀切（one-size-fits-all）的方式来刻画。它们可能包含长顺序 I/O 或移动的热点（moving hot spots）。时间局部性（temporal locality）的频率和尺度也可能随时间变化。它们可能在稳定、重复的访问模式与带有瞬态聚簇引用的访问模式之间波动。没有任何静态的、*先验*固定的替换策略能在这样的访问模式上表现良好。我们要寻找的是一个能以在线、即时（on-the-fly）方式适应这种动态演化负载的缓存替换策略。

我们提出一种新的缓存替换策略，即自适应替换缓存 ARC。ARC 背后的基本思想是维护两个页的 LRU 列表。一个列表（记作 L1）存放「最近」只被访问过一次的页；另一个列表（记作 L2）存放「最近」被访问过至少两次的页。短时间内被访问过两次的项到达间隔（inter-arrival rate）低，因而被视为「高频」。于是我们把 L1 看作捕捉「新近性」，把 L2 看作捕捉「频率」。我们尽力让这两个列表保持大致相同的大小，即缓存大小 c。两个列表合起来恰好记住缓存所能容纳页数两倍的页。换句话说，ARC 维护一个*缓存目录（cache directory）*，其记住的页数是缓存内存中页数的两倍。在任意时刻，ARC 从 L1 和 L2 中各选取数量可变的最近页保留在缓存中。从列表 L1 中选取的确切页数是一个可调参数，它被自适应且持续地调节。令 FRC_p 表示这样一个*固定替换策略*：它试图在任何时候都把 L1 中最近的 p 个页和 L2 中最近的 c − p 个页保留在缓存中。在任一给定时刻，ARC 策略的行为类似于某个固定 p 的 FRC_p。但 ARC 可能此时表现得像 FRC_p，彼时又表现得像 FRC_q（p ≠ q）。关键的新想法是自适应地——随负载的演化——决定在任一给定时刻从每个列表中各保留多少最靠前的页。我们通过一条*学习规则*来实现这种在线、即时的自适应，它使 ARC 能快速而有效地跟踪负载。学习规则的效果是在参数 p 上诱导出一种「随机游走（random walk）」。直观地说，通过从最近的过去学习，ARC 试图把最有可能在不久的将来被使用的页留在缓存中。它相当于一个检测并跟踪时间局部性的过滤器。如果在负载的某一阶段，新近性（或频率）变得重要，那么 ARC 会检测到这一变化，并把自己配置成能利用这一机会的形态。我们认为 ARC 是在*动态地、自适应地、持续地*在新近性与频率之间做平衡——以*在线*、*自调优*的方式——以响应不断演化、可能发生变化的访问模式。

我们用实验证明，ARC 与策略 FRC_p 表现相当，后者把缓存的固定一部分分给最近页、其余固定部分分给高频页——即便后者对参数 p 使用的是离线选出的、依赖于具体负载和缓存大小的最优固定取值。在这个意义上，ARC 是*经验上通用的*[^1]。令人惊讶的是，完全在线的 ARC 的性能可以与 LRU-2、2Q、LRFU、LIRS 相媲美——即便这些策略使用的是以离线方式挑选的最优调优参数。ARC 策略与在线自适应策略 MQ 相比也不逊色。

实现 ARC 只需要两个 LRU 列表。因此，ARC 的实现难度不超过 LRU，每次请求具有常数时间复杂度，并且相对 LRU 只需略高一点的空间开销。在一个真实实现中，我们发现 ARC 的空间开销是缓存大小的 0.75%。我们称 ARC 是*低开销（low overhead）*的。相比之下，LRU-2 和 LRFU 每次请求都需要对数时间复杂度。其结果是，在我们的全部模拟中，LRU-2 比 ARC 和 LRU 慢 2 倍，而 LRFU 可以比 ARC 和 LRU 慢多达 50 倍。

ARC 策略具备*抗扫描性*，即它允许只出现一次的顺序读请求穿过缓存，而不会把具有时间局部性的页冲刷出去。基于同样的理由，它也能有效应对长时间的低时间局部性阶段。

最后，在大量真实负载上——取自 CODASYL、14 个工作站磁盘驱动器、一个商用 ERP 系统、一个类 SPC1 的合成基准[^2]，以及 Web 搜索请求——我们证明 ARC 显著优于 LRU。举例而言，对一个工作站磁盘驱动器负载，在 16MB 缓存下，LRU 的命中率为 4.24%，而 ARC 达到 23.82%；对一个类 SPC1 基准，在 4GB 缓存下，LRU 的命中率为 9.19%，而 ARC 达到 20%。

### C. 本文结构简述（A Brief Outline of the Paper）

第 II 节简要回顾相关工作，为 ARC 提供背景。第 III 节引入一类替换策略，并证明该类包含 LRU 作为特例。第 IV 节介绍 ARC 策略。第 V 节给出在多种负载上的实验结果。最后，第 VI 节给出结论。

## II. 已有工作：简要回顾（Prior Work: A Brief Review）

### A. 离线最优（Offline Optimal）

对于*先验*已知的页引用流，Belady 的 MIN 策略——替换向前距离（forward distance）最大的页——已知在命中率意义下是最优的 [12], [13]。MIN 策略给出了任何在线策略所能达到命中率的上界。

### B. 新近性（Recency）

LRU 策略总是替换最近最少使用的页 [13]。它至少可以追溯到 1965 年 [14]，实际上可能更早。LRU 的各种近似与改进层出不穷，例如增强时钟算法（enhanced clock algorithm）[15]。已知如果负载或请求流服从 LRU 栈深度分布（LRU Stack Depth Distribution，SDD），那么 LRU 就是最优策略 [16]。LRU 有若干优点，例如实现简单，并且对底层 SDD 模型的变化响应良好。然而，SDD 模型虽然捕捉了「新近性」，却没有捕捉「频率」。引用 [16, p. 282] 的话：「这在长期意义上意味着每个页被引用的可能性是均等的，因此该模型适合处理局部性的聚簇效应，而不适合处理不均匀的页引用。」

### C. 频率（Frequency）

独立引用模型（Independent Reference Model，IRM）提供了一种捕捉频率概念的负载刻画。具体而言，IRM 假设每次页引用都是从辅存全部页集合上的一个固定分布中独立抽取的。在 IRM 模型下，替换最不经常使用页的 LFU 策略已知是最优的 [16], [17]。LFU 策略有几个缺点：它的实现复杂度对数于缓存大小；几乎不关注最近的历史；而且不能很好地适应变化的访问模式，因为它会积累频率计数很高但可能已不再有用的陈旧页。

较新的算法 LRU-2 [18], [19] 在近似 LFU 的同时，消除了 LFU 对页引用频率分布演化缺乏适应性的问题。这是实践上的一大步。其基本思想是为每个页记住最近两次被请求的时间，并替换倒数第二次引用（penultimate reference）最久远的页。在 IRM 假设下，已知在最多知道每页最近两次引用的所有在线算法中，LRU-2 的期望命中率最高 [19]。该算法已被证明在若干轨迹上表现良好 [18], [20]。尽管如此，LRU-2 仍有两个实际局限 [20]：（i）它需要维护一个优先队列，因此实现复杂度是对数的；（ii）它包含一个关键的可调参数，即*相关信息周期（Correlated Information Period，CIP）*，它大致刻画一个最近只被访问过一次的页应当在缓存中保留多长时间。

在实践中，对数级的实现复杂度是一项严重的开销，见表 I。2Q [20] 缓解了这一局限，把每次请求的实现复杂度降为常数。2Q 算法用一个简单的 LRU 列表取代 LRU-2 中使用的优先队列；除此之外它与 LRU-2 类似。ARC 策略的计算开销与 2Q 相近，而两者都优于 LRU-2，见表 I。

![表 I](images/p03-table1-overhead.png)

**表 I**：多种缓存算法在轨迹 P9 上的计算开销比较。该轨迹在一台运行 Windows NT 的工作站上用捕获磁盘请求的 Vtrace 采集；轨迹详情见第 V-A 节。缓存大小 c 表示 512 字节页的数目。为得到上面报告的数字，我们假设一次未命中的代价与一次命中相同。这样可以把注意力完全集中在缓存算法的「簿记（book-keeping）」开销上。所有时间数字的单位都是秒，用 GNU C 编译器 "time.h" 中的 "clock()" 子程序获得。可以看出，ARC 与 2Q 的计算开销与 LRU 基本相同；还可以看出，LRU-2 的开销约为 LRU 的两倍，而 LRFU 与 LRU 相比可能有非常大的开销。同样的总体结论对我们检验过的所有轨迹都成立。

表 II 显示，参数 CIP 的取值对 LRU-2 的性能有决定性影响。可以看出，没有任何一个固定的*先验*取值能在各种缓存大小下都表现一致地好，因此审慎选择该参数对取得良好性能至关重要。进一步，我们发现在我们考察过的各种负载和缓存大小上，也没有任何一个*先验*取值能表现一致地好。例如，很小的 CIP 参数取值对按 IRM 生成的稳定负载表现良好，而较大的取值对按 SDD 生成的负载表现良好。事实上，此前已有人指出 [20]「很难精确地为该算法的可调参数建模」。这凸显了在线、即时自适应的必要性。

遗憾的是，LRU-2 的第二个局限在 2Q 中依然存在。作者引入了两个参数（K_in 与 K_out），并指出「固定这些参数可能是一个调优问题……」[20]。参数 K_in 本质上与 LRU-2 中的参数 CIP 相同。同样地，[21] 也指出「K_in 和 K_out 是 2Q 中预先确定的参数，需要仔细调优，并且对负载类型敏感」。由于篇幅限制，我们只对 LRU-2 给出了表 II，但我们观察到 2Q 对负载和缓存大小也有类似的依赖性。

![表 II](images/p04-table2-lru2-cip.png)

**表 II**：算法 LRU-2 在轨迹 P12 上、可调参数 CIP 取不同值和不同缓存大小下取得的命中率（百分比）。轨迹 P12 在一台运行 Windows NT 的工作站上用捕获磁盘请求的 Vtrace 采集，轨迹详情见第 V-A 节。缓存大小 c 表示 512 字节页的数目。

在从理论上分析了如何设置参数 K_out 之后，[20] 得出结论：「由于该公式需要对未命中率的先验估计，它在实际调优中用处不大。」他们建议 K_out = 0.5c「几乎总是一个好的选择」。

另一个较新的算法是低访问间隔新近性集合（Low Inter-reference Recency Set，LIRS）[21]。该算法维护一个大小可变的 LRU 栈，其 LRU 端的页是第 L_lirs 个最近被访问过至少两次的页，其中 L_lirs 是一个参数。在栈中的所有页里，该算法把最近被访问过至少两次的全部 L_lirs 个页保留在缓存中，同时还保留 L_hirs 个最近只被访问过一次的页。参数 L_hirs 类似于 LRU-2 的 CIP 或 2Q 的 K_in。作者建议把 L_hirs 设为缓存大小的 1%。这一选择对按 IRM 生成的稳定负载表现良好，但对那些按 SDD 生成的、对 LRU 友好的负载则不然。正如 CIP 影响 LRU-2、K_in 影响 2Q 一样，我们发现参数 L_hirs 对 LIRS 有决定性影响。LIRS 的另一个局限是它需要某种「栈剪枝（stack pruning）」操作，最坏情况下可能要触及缓存中非常多的页。这意味着 LIRS 的开销只在期望意义上是常数时间，而不像 LRU 那样在最坏情况下也是常数。最后，LIRS 栈可能无限增长，因此需要*先验*限制其大小。

我们把最近只被访问过一次的项与最近被访问过至少两次的项分开的想法，与 LRU-2、2Q、LIRS 中的类似想法相关。然而，我们的列表 L1 与 L2 的确切结构，以及我们算法自调优、自适应的特性，在这些论文中都没有对应物。

### D. 新近性与频率（Recency and Frequency）

近几年来，人们的兴趣集中在把新近性与频率结合起来。若干论文尝试以各种方式结合新近性与频率，以弥合 LRU 与 LFU 之间的鸿沟。我们将提及这个方向上的两个启发式算法。

基于频率的替换（Frequency-based replacement，FBR）策略 [22] 维护一个 LRU 列表，但把它分成三段：新（new）、中（middle）、旧（old）。对缓存中的每个页还维护一个计数器。缓存命中时，命中页被移动到新段的 MRU 位置；此外，如果命中页原本在中段或旧段，则其引用计数加一。其核心思想称为*剔除局部性因素（factoring out locality）*：如果命中页原本就在新段，则不增加引用计数。缓存未命中时，替换旧段中引用计数最小的页。该算法的一个局限是：为了防止引用计数很高但近期未被使用的陈旧页污染缓存，算法必须周期性地重新调整（rescale）所有引用计数。该算法还有若干可调参数，即三段各自的大小，以及控制周期性调整的另外一些参数 C_max 与 A_max。同样地，与 LRU-2 和 2Q 的情形非常相似，可调参数的不同取值可能各自适合不同的负载或不同的缓存大小。FBR 的历史重要性在于它是最早把新近性与频率结合起来的论文之一。已有工作表明 FBR 的性能与 LRU-2、2Q、LRFU 相近 [23]。

最近，有人研究了一类涵盖（subsume）LRU 与 LFU 的策略，即最近最少/最不经常使用（Least Recently/Frequently Used，LRFU）[23]。初始时给每个页 x 赋值 C(x) = 0，并在每个时刻 t 按如下规则更新：

![LRFU 更新公式](images/p04-eq-lrfu.png)

其中 λ 是一个可调参数。事后来看，我们很容易认出这条更新规则是一种*指数平滑（exponential smoothing）*，这在统计学中被广泛使用。LRFU 策略替换 C(x) 值最小的页。直观上，当 λ 趋近 0 时，C 值就约等于页 x 的出现次数，LRFU 退化为 LFU；当 λ 趋近 1 时，由于指数衰减，C 值强调新近性，LRFU 退化为 LRU。该算法的性能决定性地依赖于 λ 的选择，见 [23, Figure 7]。后来的自适应版本，即自适应 LRFU（Adaptive LRFU，ALRFU），会动态调整参数 λ [24]。即便如此，LRFU 仍有两个阻碍其实用的根本局限：（i）LRFU 和 ALRFU 都需要一个额外的可调参数来控制相关引用（correlated references），该参数的选择很要紧，见 [23, Figure 8]；（ii）LRFU 每次请求的实现复杂度在常数到对数于缓存大小之间波动。然而，由于要做乘法和指数运算，它的实际复杂度甚至显著高于 LRU-2，见表 I。可以看出，当 λ 取值较小时，LRFU 可以比 LRU 和 ARC 慢多达 50 倍。这样的开销可能把更高命中率带来的全部收益都抵消掉。

### E. 时间距离分布（Temporal Distance Distribution）

最近，[25] 研究了一种多队列替换策略 MQ。其思想是使用 m 个（通常 m = 8）LRU 队列：Q_0, …, Q_{m−1}，其中 Q_i 存放最近被访问过至少 2^i 次、但不超过 2^{i+1} − 1 次的页。该算法还维护一个历史缓冲区 Q_out。页命中时，页的频率计数加一，页被放到相应队列的 MRU 位置，并把它的 *expireTime* 设为 *currentTime* + *lifeTime*，其中 *lifeTime* 是一个可调参数。每次访问时都会检查各队列 LRU 页的 *expireTime*，如果小于 *currentTime*，则把该页移到下一级（更低）队列的 MRU 位置。*lifeTime* 的最优取值和 Q_out 的长度都取决于负载和缓存大小。

MQ 算法是为存储控制器设计的。由于上游缓存的存在，对同一页的两次连续访问之间的时间距离相对较长。该算法假设时间距离呈「山丘（hill）」形状。在此设定下，*lifeTime* 的推荐取值是时间距离的峰值，并且可以针对每个负载动态估计。

ARC 算法对时间距离分布的形状不做这种苛刻的假设，因此有望在更宽的负载范围内保持稳健。此外，MQ 要在能检测到峰值时间距离的可度量变化之后才会适应负载的演化，而 ARC 由于持续自适应，能敏捷地跟踪演化中的负载。虽然 MQ 的开销是常数时间，它仍需在每次请求时检查 m 个队列的 LRU 页的时间戳，因此其开销高于 LRU、ARC 和 2Q。例如，在表 I 的场景中，取 m = 8 时，其开销在各种缓存大小下介于 36 到 54 秒之间。

### F. 使用多个专家的缓存（Caching using Multiple Experts）

最近，[26] 提出了一种主策略（master-policy）：它同时模拟多个缓存策略（具体为 12 个策略），并在任一给定时刻自适应地、动态地把竞争策略之一选为「胜者」并切换过去。正如作者所言，他们「不是开发一个新的缓存策略」，而是在多个相互竞争的策略中选出最好的那个。由于 ARC（或上面讨论的其他任何策略）都可以作为其中一个竞争策略，这两种思路是完全互补的。从实践角度看，主策略的一个局限是它必须模拟所有竞争策略，因此需要很高的空间和时间开销。最近，[27] 把上述想法应用到了分布式缓存。

### G. 幽灵缓存（Ghost Caches）

在本文中，我们将维护一个比支撑底层缓存所需更大的缓存目录。这样的目录称为*影子缓存（shadow cache）*或*幽灵缓存（ghost cache）*。此前，幽灵缓存已被用于多种缓存替换算法，如 2Q、MQ、LRU-2、ALRFU、LIRS，用来记住最近被淘汰的缓存页。最近，在研究如何让存储阵列的缓存与客户端缓存更互斥（exclusive）时，[28] 用幽灵缓存模拟了两个 LRU 列表：一个用于磁盘读的块，另一个用于被客户端降级（client-demoted）的块。然后利用幽灵 LRU 列表上的命中率，自适应地确定每类数据在 LRU 列表中的合适插入点。

### H. 小结（Summary）

与需要离线选择可调参数的 LRU-2、2Q、LIRS、FBR、LRFU 不同，我们的替换策略 ARC 是在线的、完全自调优的。最重要的是，ARC 是经验上通用的。ARC 策略不维护频率计数，因此与 LFU 和 FBR 不同，它没有周期性重调计数的负担。同样，与 LIRS 不同，ARC 策略不需要可能无界的空间开销。与 MQ 相比，ARC 策略可能适用于更宽的负载范围、能快速适应演化的负载，并且计算开销更小。最后，ARC、2Q、LIRS、MQ、FBR 的实现复杂度都是常数时间，而 LFU、LRU-2、LRFU 的实现复杂度是对数的。
## III. 一类替换策略（A Class of Replacement Policies）

令 c 表示以页数计的缓存大小。对于缓存替换策略 π，当我们想强调该策略所管理的页数时，写作 π(c)。

我们首先引入一个策略 DBL(2c)，它管理并记住的页数是缓存中实际页数的两倍。相对于策略 DBL，我们再引入一类新的缓存替换策略 Π(c)。

### A. 双倍缓存与一个替换策略（Double Cache and a Replacement Policy）

假设我们有一个能容纳 2c 个页的缓存。我们现在描述管理这样一个缓存的替换策略 DBL(2c)。我们将利用这一构造来引出针对大小为 c 的缓存的自适应替换策略。

缓存替换策略 DBL(2c) 维护两个大小可变的列表 L1 与 L2：前者存放*最近只被访问过一次*的页，后者存放*最近被访问过至少两次*的页。确切地说，一个页在 L1 中，当且仅当它自上次从 L1 ∪ L2 中被移除以来恰好被请求过一次，或者它只被请求过一次且从未从 L1 ∪ L2 中被移除。类似地，一个页在 L2 中，当且仅当它自上次从 L1 ∪ L2 中被移除以来被请求过不止一次，或者它被请求过不止一次且从未从 L1 ∪ L2 中被移除。替换策略是：

> 若 L1 恰好含有 c 个页，则替换 L1 中的 LRU 页；否则，替换 L2 中的 LRU 页。

该替换策略试图使两个列表的大小趋于相等。我们在图 1 中给出刻画 DBL 的完整算法，并在图 2 中以图形方式展示其结构。两个列表的大小可以波动，但算法保证以下不变量始终成立：

0 ≤ |L1| + |L2| ≤ 2c，0 ≤ |L1| ≤ c，0 ≤ |L2| ≤ 2c。

![图 1](images/p06-fig1-dbl-algo.png)

**图 1**：管理缓存中 2c 个页的缓存替换策略 DBL 的算法。

![图 2](images/p06-fig2-dbl-structure.png)

**图 2**：缓存替换策略 DBL 的总体结构。缓存被划分为两个 LRU 列表：L1 与 L2。前者存放「最近」只被访问过一次的页，后者存放「最近」被访问过至少两次的页。在视觉上，列表 L2 与 L1 相比是倒置的，这使我们可以把两个列表中较新的项看作在上图中彼此更靠近。替换策略在 L1 恰好含有 c 个页时删除 L1 中的 LRU 页；否则，替换 L2 中的 LRU 页。

### B. 一类新的策略（A New Class of Policies）

我们现在提出一类新的策略 Π(c)。直观地说，这一类中的按需调页策略会跟踪「由 DBL 管理的大小为 2c 的缓存」中本应存在的全部 2c 个项，但在任一给定时刻只把其中（至多）c 个实际保存在缓存里。

令 L1 与 L2 为 DBL(2c) 所关联的两个列表。令 Π(c) 表示这样一类按需调页缓存替换策略：对每个策略 π(c) ∈ Π(c)，都存在列表 L1 的一个动态划分——顶部（top portion）T1^π 与底部（bottom portion）B1^π——以及列表 L2 的一个动态划分——顶部 T2^π 与底部 B2^π——使得

- A.1 列表 T1^π 与 B1^π 不相交，列表 T2^π 与 B2^π 也不相交，且

  L1 = T1^π ∪ B1^π 以及 L2 = T2^π ∪ B2^π。

- A.2 若 |L1 ∪ L2| < c，则 B1^π 与 B2^π 都为空。
- A.3 若 |L1 ∪ L2| ≥ c，则 T1^π 与 T2^π 合起来恰好含有 c 个页。
- A.4 或者 T1^π（相应地，T2^π）或 B1^π（相应地，B2^π）为空，或者 T1^π（相应地，T2^π）中的 LRU 页比 B1^π（相应地，B2^π）中的 MRU 页更新。
- A.5 对所有轨迹、在每个时刻，T1^π ∪ T2^π 所含的页恰好就是策略 π(c) 会维护在缓存中的那些页。

策略 π 的总体结构如图 3 所示。由条件 A.1 与 A.5 可知，由 π(c) 管理的大小为 c 的缓存中所含的页，永远是 DBL(2c) 所管理页的一个子集。由于 Π(c) 中的任何策略都必须跟踪本应在 DBL(2c) 中的所有页，它所需的空间开销本质上是 LRU 的两倍。

![图 3](images/p07-fig3-generic-policy.png)

**图 3**：一般缓存替换策略 π(c) ∈ Π(c) 的总体结构。列表 L1 与 L2 与图 2 中的完全相同。列表 L1 被划分为顶部 T1^π 与底部 B1^π；类似地，列表 L2 被划分为顶部 T2^π 与底部 B2^π。策略 π(c) 把 T1^π ∪ T2^π 中的页维护在缓存中。

**注记 III.1**　条件 A.4 意味着：如果 L1（相应地，L2）中的某个页被保留，那么 L1（相应地，L2）中所有比它更新的页也必须全部保留在缓存中。因此，策略 π(c) 可以被看作是在「撇取」L1 与 L2 顶部（也就是最新）的少量页。假设我们用某个 π(c) ∈ Π(c) 管理一个缓存，并且再假设缓存已满，即 |T1^π ∪ T2^π| = c。那么由条件 A.4 可知，从此往后，对任何轨迹，在缓存未命中时，策略 π(c) 只有两个可选*动作（actions）*：（i）替换 T1^π 中的 LRU 页；或（ii）替换 T2^π 中的 LRU 页。

### C. LRU

我们现在证明策略 LRU(c) 包含在类 Π(c) 之中。特别地，我们证明最近的 c 个页总会包含在 DBL(2c) 中。要看清这一事实，注意 DBL(2c) 删除的要么是 L1 中的 LRU 项，要么是 L2 中的 LRU 项。在第一种情形下，L1 必然恰好含有 c 个项（见图 1 的情形 II(A)）；在第二种情形下，L2 必然含有至少 c 个项（见图 1 的情形 II(B)(1)）。因此，DBL 永远不会删除最近被访问的 c 个页中的任何一个，从而总是包含含有 c 个项的 LRU 缓存中的全部页。由此可知，必然存在把列表 L1 与 L2 动态划分为 T1^LRU、B1^LRU、T2^LRU、B2^LRU 的一种方式，使条件 A.1–A.5 成立。因此，策略 LRU(c) 如所声称的那样包含在类 Π(c) 中。

反过来，如果我们考虑某个正整数 c′ < c 的 DBL(2c′)，那么最近的 c 个页未必总在 DBL(2c′) 中。例如，考虑轨迹 1, 2, …, c, 1, 2, …, c, …, 1, 2, …, c, …。对这条轨迹，随着轨迹长度增加，LRU(c) 的命中率趋近 1，而对任何 c′ < c，DBL(2c′) 的命中率为零。上述注记说明了为什么把缓存目录 DBL 的大小选为 2c。

## IV. 自适应替换缓存（Adaptive Replacement Cache）

### A. 固定替换缓存（Fixed Replacement Cache）

我们现在描述类 Π(c) 中的一个*固定替换缓存（fixed replacement cache）*FRC_p(c)，其中 p 是可调参数，0 ≤ p ≤ c。策略 FRC_p(c) 满足条件 A.1–A.5。为简洁起见，记 T_{1,p} ≡ T1^{FRC_p(c)}、T_{2,p} ≡ T2^{FRC_p(c)}、B_{1,p} ≡ B1^{FRC_p(c)}、B_{2,p} ≡ B2^{FRC_p(c)}。

FRC_p(c) 满足的关键附加条件是：它试图在列表 T_{1,p} 中恰好保留 p 个页、在列表 T_{2,p} 中恰好保留 c − p 个页。换句话说，策略 FRC_p(c) 试图把列表 L1 顶部（最新）的恰好 p 个页与列表 L2 顶部（最新）的 c − p 个页保留在缓存中。直观上，参数 p 是列表 T_{1,p} 的*目标大小（target size）*。根据注记 III.1，替换策略为：

- B.1 若 |T_{1,p}| > p，则替换 T_{1,p} 中的 LRU 页。
- B.2 若 |T_{1,p}| < p，则替换 T_{2,p} 中的 LRU 页。
- B.3 若 |T_{1,p}| = p 且未命中的页在 B_{1,p}（相应地，B_{2,p}）中，则替换 T_{2,p}（相应地，T_{1,p}）中的 LRU 页。

最后一条替换决策带有一定任意性，如果需要也可以采取别的做法。图 4 中的子程序 REPLACE 与 B.1–B.3 一致。

### B. 策略（The Policy）

我们现在介绍类 Π(c) 中的自适应替换策略 ARC(c)。在任一时刻，只要知道某个*自适应参数（adaptation parameter）*p ∈ [0, c]，ARC 策略的行为就被完全刻画。对给定的 p 值，ARC 的行为与 FRC_p 完全相同。但 ARC 与 FRC 的不同之处在于：它不是在整个负载期间对参数 p 使用一个固定值。ARC 策略响应观察到的负载，持续地对 p 进行适应与调节。

令 T1^ARC、B1^ARC、T2^ARC、B2^ARC 表示对应于 ARC 的对 L1 与 L2 的动态划分。为简洁起见，记 T1 ≡ T1^ARC、T2 ≡ T2^ARC、B1 ≡ B1^ARC、B2 ≡ B2^ARC。

ARC 策略响应观察到的负载，动态地决定在任一给定时刻替换哪个项。具体而言，根据注记 III.1，在缓存未命中时，ARC 依据当时自适应参数 p 的取值，自适应地决定是替换 T1 中的 LRU 页还是替换 T2 中的 LRU 页。参数 p 背后的直觉是：它是列表 T1 的*目标大小*。当 p 接近 0（相应地，c）时，可以认为算法偏向 L2（相应地，L1）。

我们在图 4 中给出完整的 ARC 策略。如果去掉其中两处「ADAPTATION（自适应）」步骤，并把参数 p *先验*固定为某个给定值，得到的算法恰好就是 FRC_p。

图 4 中的算法还隐式地模拟了列表 L1 = T1 ∪ B1 与 L2 = T2 ∪ B2。以这种方式得到的列表 L1 与 L2 与图 1 中的列表完全相同。具体来说，图 4 中的情形 I、II、III 对应图 1 中的情形 I；类似地，图 4 中的情形 IV 对应图 1 中的情形 II。

### C. 学习（Learning）

该策略持续地修正参数 p。学习背后的基本直觉是：如果 B1 中发生命中，那么我们应当增大 T1 的大小；如果 B2 中发生命中，那么我们应当增大 T2 的大小。于是，在 B1 命中时，我们增大 p（即 T1 的目标大小）；在 B2 命中时，我们减小 p。当我们增大（相应地，减小）p 时，也就隐式地减小（相应地，增大）了 T2 的目标大小 c − p。对 p 的修正幅度也非常重要。量 δ1 与 δ2 控制修正的幅度，它们被称为*学习率（learning rates）*。学习率取决于列表 B1 与 B2 的大小。在 B1 命中时，若 B1 的大小至少与 B2 相当，则把 p 加 1；否则，把 p 增加 |B2|/|B1|。所有增量都以 c 为上限。因此，B1 越小，增量越大。类似地，在 B2 命中时，若 B2 的大小至少与 B1 相当，则把 p 减 1；否则，把 p 减少 |B1|/|B2|。所有减量都以 0 为下限。因此，B2 越小，减量越大。其思想是把资源「投资」到当前表现最好的那个列表上。正如我们将在下一节展示的，大量这类小幅增减对 p 的复合效应是相当深远的。我们可以粗略地把这条学习规则看作在参数 p 上诱导出一种「随机游走」。

注意，ARC 从不自满、从不停止适应。因此，如果负载从一个非常稳定的 IRM 生成模式突然切换到一个瞬态的 SDD 生成模式，或者反过来，ARC 都会跟踪这一变化并相应地自我调整，以利用新的机会。算法根据最近的过去，持续修正在 L1 与 L2 上的「投资」方式。

### D. 抗扫描性（Scan-Resistant）

注意，一个全新的页——即不在 L1 ∪ L2 中的页——总是被放到 L1 的 MRU 位置。它从那里逐渐向 L1 的 LRU 位置移动。除非它在被从 L1 淘汰之前被再次使用，否则它永远不会影响 L2。因此，一长串一次性的顺序读会穿过 L1，而不会把 L2 中可能很重要的页冲刷出去。在这个意义上，ARC 是*抗扫描的*：它只会冲刷 T1 中的页，而不会冲刷 T2 中的页。此外，可以论证，当一次扫描开始时，B1 中的命中会比 B2 中的更少，因而依据学习规则的作用，列表 T2 会以 T1 为代价增长。这进一步增强了 ARC 对扫描的抵抗力。

### E. 额外历史（Extra History）

除了缓存中的 c 个页之外，ARC 算法还记住 c 个最近被淘汰的页。一个有趣的问题是：能否在 ARC 中引入更多的历史信息来进一步改进它。假设我们被允许额外记住 k 个页。我们现在演示如何实现这一步。定义一个 LRU 列表 Z，存放在图 4 算法的情形 IV(A) 中被从列表 L1 丢弃的页。
![图 4](images/p09-fig4-arc-algo.png)

**图 4**：自适应替换缓存的算法。该算法完全自成一体，可以直接作为实现的基础。算法不需要任何可调参数作为输入。我们从空缓存和空缓存目录出发。ARC 对应 T1 ∪ T2，DBL 对应 T1 ∪ T2 ∪ B1 ∪ B2。

从列表 L2 中丢弃的页不放入 Z 列表。列表 Z 的大小随时间可变。在任一时刻，Z 是满足以下条件的最长列表：（a）|Z| ≤ k；（b）Z 中最旧的页比列表 L2 中最旧的页更新。Z 列表与 [21] 中的 LIRS 栈相关。

Z 列表可以按如下方式构造和使用。每当 L1 的 LRU 页在图 4 的情形 IV(A) 中被丢弃时，就把被丢弃的页设为列表 Z 中的 MRU 页；若 |Z| > k，则丢弃 Z 中的 LRU 页。而每当 L2 的 LRU 页在图 4 的情形 IV(B) 中被丢弃时，要确保 Z 中最旧的页比列表 L2 中*新的*最旧页更新；否则，不断丢弃 Z 列表中的页直到该条件被满足。后一步骤可能不得不从 Z 中丢弃任意多的页，因此所得算法只在期望意义上是常数时间的。最后，当命中发生在列表 Z 中时，把命中页移到列表 L2 的顶端。Z 中的命中不触发任何自适应调整。我们把所得算法记作 ARC(c, k)。在我们的实验中，我们将聚焦于 ARC(c) = ARC(c, 0)。
## V. 实验结果（Experimental Results）

### A. 轨迹（Traces）

表 III 汇总了本文使用的各条轨迹。这些轨迹捕获了数据库、Web 服务器、NT 工作站以及一个面向存储控制器的合成基准的磁盘访问。所有轨迹都已经被上游缓存过滤过，因此能代表存储控制器、磁盘或 RAID 控制器所看到的负载。

| 轨迹名 | 请求数 | 不同页数 |
|---|---:|---:|
| OLTP | 914145 | 186880 |
| P1 | 32055473 | 2311485 |
| P2 | 12729495 | 913347 |
| P3 | 3912296 | 762543 |
| P4 | 19776090 | 5146832 |
| P5 | 22937097 | 3403835 |
| P6 | 12672123 | 773770 |
| P7 | 14521148 | 1619941 |
| P8 | 42243785 | 977545 |
| P9 | 10533489 | 1369543 |
| P10 | 33400528 | 5679543 |
| P11 | 141528425 | 4579339 |
| P12 | 13208930 | 3153310 |
| P13 | 15629738 | 2497353 |
| P14 | 114990968 | 13814927 |
| ConCat | 490139585 | 47003313 |
| Merge(P) | 490139585 | 47003313 |
| DS1 | 43704979 | 10516352 |
| SPC1 like | 41351279 | 6050363 |
| S1 | 3995316 | 1309698 |
| S2 | 17253074 | 1693344 |
| S3 | 16407702 | 1689882 |
| Merge (S) | 37656092 | 4692924 |

**表 III**：本文使用的各条轨迹汇总。一条轨迹中不同页的数目称为它的「足迹（footprint）」。

轨迹 OLTP 曾在 [18], [20], [23] 中使用。它包含对一个 CODASYL 数据库为时一小时的引用。轨迹 P1–P14 采集自运行 Windows NT 的多台工作站，使用通过设备过滤器捕获磁盘操作的 Vtrace 工具。这些轨迹历经数月采集而成，见 [29]。这些轨迹的页大小为 512 字节。轨迹 ConCat 由 P1–P14 拼接（concatenate）而成。类似地，轨迹 Merge(P) 由 P1–P14 按每条请求的时间戳合并（merge）而成，目的是合成一条可能与小型存储控制器所见负载相似的轨迹。轨迹 DS1 取自某商业站点上运行的数据库服务器，该服务器在一个商用数据库之上运行 ERP 应用；该轨迹长达七天，见 [30]。我们还采集了类 SPC1 合成基准的一条轨迹，其中除随机访问外还包含长顺序扫描。关于生成该基准所用数学算法的精确描述，见 [31], [32], [33]。该轨迹的页大小为 4 KB。最后，我们考虑 S1、S2、S3 三条轨迹，它们是一个大型商业搜索引擎响应各种 Web 搜索请求而发起的磁盘读访问。轨迹 S1 采集时长约一小时，S2 约四小时，S3 约六小时。这些轨迹的页大小为 4 KB。轨迹 Merge(S) 由 S1–S3 按每条请求的时间戳合并而成。

对所有轨迹，我们只考虑读请求。本文报告的所有命中率都是*冷启动（cold start）*的。我们将以百分比（%）报告命中率。

### B. OLTP

对这条被充分研究过的轨迹，我们在表 IV 中把 ARC 与多种算法进行比较。FBR 与 LIRS 的可调参数按其原始论文设置。LRU-2、2Q、LRFU 的可调参数以离线方式选取：尝试不同参数并为每个缓存大小挑选最优结果。MQ 的参数 *lifeTime* 是动态估计的，其历史大小设为缓存大小，因而空间开销与 ARC 相当。ARC 算法是自调优的，不需要任何用户指定的参数。可以看出，ARC 优于所有在线算法，并与离线算法 LRU-2、2Q、LRFU 相当。其中 LFU、FBR、LRU-2、2Q、LRFU 与 MIN 的数字与 [23] 报告的完全一致。

### C. 两条轨迹：P8 与 P12（Two Traces: P8 and P12）

对 P8 与 P12 两条轨迹，我们在表 V 中给出 ARC 与 LRU、2Q、LRU-2、LRFU、LIRS 的命中率比较。2Q、LRU-2、LRFU、LIRS 的可调参数以离线方式选取：尝试不同参数并为每条轨迹、每个缓存大小挑选最优结果。可以看出，ARC 优于 LRU，并且即便这些算法使用最优离线参数，ARC 的表现也与 2Q、LRU-2、LRFU、LIRS 接近。为简洁起见，我们只展示了两条轨迹上的结果，但同样的总体结论对我们检验过的所有轨迹都继续成立[^3]。

### D. ARC 与 2Q（ARC and 2Q）

在表 V 中，我们把 ARC 与使用其可调参数 K_in 的最优固定离线取值的 2Q 进行了比较。在表 VI 中，我们把 ARC 与同样在线运行、但被强制使用「合理」可调参数取值——具体为 K_in = 0.3c 与 K_out = 0.5c [20]——的 2Q 进行比较。可以看出，ARC 优于 2Q。
![表 IV](images/p11-table4-oltp.png)

**表 IV**：在 OLTP 轨迹上 ARC 与多种缓存算法的命中率比较。所有命中率均以百分比报告。可以看出，ARC 优于 LRU、LFU、FBR、LIRS 与 MQ，并且即便 LRU-2、2Q、LRFU 使用最优离线参数，ARC 也与它们表现相当。

![表 V（P8）](images/p11-table5-p8.png)

![表 V（P12）](images/p11-table5-p12.png)

**表 V**：在轨迹 P8 与 P12 上 ARC 与多种缓存算法的命中率比较。所有命中率均以百分比报告。可以看出，ARC 优于 LRU，并且即便 2Q、LRU-2、LRFU、LIRS 使用最优离线参数，ARC 的表现也与它们接近。在轨迹 P8 上，ARC 在某些缓存大小下优于 MQ，而 MQ 在另一些缓存大小下优于 ARC。在轨迹 P12 上，ARC 全面优于 MQ。

### E. ARC 与 MQ（ARC and MQ）

从表 V 可以看出，对轨迹 P8，ARC 在某些缓存大小下优于 MQ，而 MQ 在另一些缓存大小下优于 ARC。此外还可以看出，对轨迹 P12，ARC 全面优于 MQ。

负载 SPC1 与 Merge(S) 都代表发给存储控制器的请求。在表 VI 中，我们比较 LRU、MQ、ARC 在这些负载上的命中率。可以看出，MQ 优于 LRU，而 ARC 同时优于 MQ 与 LRU。这些结果相当出人意料，因为 MQ 算法正是专为存储服务器设计的。

我们将在图 7 中展示 ARC 能快速跟踪一个不断演化的负载，即 P4——它在新近性与频率两个极端之间来回波动。对轨迹 P4，我们在表 VII 中比较 LRU、MQ、ARC 的命中率。可以清楚地看出，ARC 优于另外两个算法。LRU 是为新近性设计的，而 MQ 是为时间距离分布稳定的负载设计的，因此从设计上说，两者都无法有意义地跟踪这一负载。

综合来看，表 V、VI、VII 表明，ARC 很可能在比 MQ 更宽的负载范围内有效。另外，虽然两者都具有常数时间复杂度，但 ARC 的常数更小，因而开销更低。最后，ARC 的自适应只需调节一个标量，而 MQ 的自适应需要维护观测到的时间距离的直方图。
![图 5](images/p12-fig5-arc-vs-lru-1.png)

**图 5**：ARC 与 LRU 取得的命中率（百分比）曲线。x 轴与 y 轴均为对数刻度。
![图 6](images/p13-fig6-arc-vs-lru-2.png)

**图 6**：ARC 与 LRU 取得的命中率（百分比）曲线。x 轴与 y 轴均为对数刻度。
![表 VI（SPC1 like）](images/p14-table6-spc1.png)

![表 VI（Merge(S)）](images/p14-table6-merge-s.png)

**表 VI**：在轨迹 SPC1 like 与 Merge(S) 上 LRU、MQ、2Q、ARC 的命中率比较。所有命中率均以百分比报告。算法 2Q 被强制使用其可调参数的「合理」取值，具体为 K_in = 0.3c 与 K_out = 0.5c。两条轨迹的页大小均为 4 KB。SPC1 like 模拟的最大缓存为 4 GB，Merge(S) 为 16 GB。

![表 VII](images/p14-table7-p4.png)

**表 VII**：在轨迹 P4 上 LRU、MQ、ARC 的命中率比较。所有命中率均以百分比报告。可以看出，ARC 优于另外两个算法。

### F. ARC 与 LRU（ARC and LRU）

我们现在聚焦于 LRU——使用最广泛的缓存替换策略。对第 V-A 节列出的所有轨迹，我们在图 5 与图 6 中绘出 ARC 相对 LRU 的命中率曲线。轨迹 P4、P8、P12、SPC1 like 与 Merge(S) 没有绘出，因为它们已在各个表中讨论过。轨迹 S1 与 S2 没有绘出，因为其结果与 S3 和 Merge(S) 几乎完全相同。轨迹 P11、P13 与 P14 出于篇幅考虑没有绘出；在这些轨迹上，ARC 全面优于 LRU。可以清楚地看出，在几乎所有轨迹和所有缓存大小下，ARC 都显著优于 LRU。在表 VIII 中，我们给出 ARC 与 LRU 在全部轨迹上的总览比较——其中我们为每条轨迹选择了一个具有实际意义的缓存大小。轨迹 SPC1 包含穿插着随机请求的长顺序扫描。可以看出，即便对这条轨迹，ARC 依靠其抗扫描性也依然优于 LRU。

![表 VIII](images/p14-table8-at-a-glance.png)

**表 VIII**：LRU 与 ARC 在各种负载上命中率的总览比较。所有命中率均以百分比报告。可以看出，ARC 优于 LRU——有时相当显著。另外，在线运行的 ARC 与使用参数 p 最优固定离线取值的 FRC 表现非常接近。

### G. ARC 是自调优且经验上通用的（ARC is Self-Tuning and Empirically Universal）

我们现在呈现我们最令人惊讶、也最耐人寻味的结果。在表 VIII 中，*可以看出，自我调优的 ARC 与对参数 p 做最优固定离线选择的策略 FRC_p 表现相当（有时甚至更好）*。这一结果对所有轨迹都成立。在这个意义上，ARC 是经验上通用的。

从表 VIII 可以看出，ARC 有时能超过离线最优的 FRC_p。例如在轨迹 P4 上就是如此。对这条轨迹，图 7 显示参数 p 在其整个取值范围内波动。由于 ARC 是自适应的，它通过动态调节 p 来跟踪负载的变化。相比之下，FRC_p 必须在整个负载期间使用单一固定的 p 取值；其离线最优值为 p = 0.1c。ARC 的性能优势由此而来。

另一方面，ARC 也可能略差于离线最优的 FRC_p。例如在轨迹 P8 上就是如此。在这条轨迹全程中，ARC 维持着一个非常小的参数 p 取值，也就是说，它在整个负载期间都偏向频率。在这种情况下，可以认为存在一个较小的最优参数区间。而由于 ARC 在不停地自适应，它永远不会锁定在某个单一固定参数上，而是围绕最优选择持续波动。这种波动使 ARC 在命中率上略逊于离线最优的 FRC_p。因此，对稳定负载，我们预期 ARC 会比离线最优的 FRC_p 略差。尽管如此，后者只是一个在实践中并不可得的理论构造。而且，即便对稳定负载，最优固定离线参数 p 的取值也依赖于负载和缓存大小。ARC 策略在不需要任何*先验*的、针对具体负载或具体缓存大小的调优的情况下，给出了对离线最优 FRC_p 的一个合理的在线近似。

### H. 对 ARC 自适应行为的进一步考察（A Closer Examination of Adaptation in ARC）

我们现在更仔细地研究自适应参数 p。对轨迹 P4 和缓存大小 c = 32768 页，我们在图 7 中绘出参数 p 随虚拟时间（即请求数）的变化。当 p 接近零时，可以认为 ARC 在强调列表 L2 的内容；当 p 接近缓存大小 32768 时，可以认为 ARC 在强调列表 L1 的内容。可以看出，参数 p 在这两个极端之间不停波动，而且两个极端都触及过。其结果是，ARC 在持续地自适应并重新配置自己。颇具戏剧性的是，ARC 策略可以在单个负载之内从频率摆向新近性再摆回来。而且，这类波动可以随负载性质的需要出现任意多次，而不需要任何*先验*知识或离线调优。诗意地说，在任何时刻，p 都随着负载所奏的曲调起舞。正是这种对变化、演进中的负载持续不歇的自适应，使 ARC 得以胜过 LRU。

![图 7](images/p15-fig7-adaptation-p4.png)

**图 7**：轨迹 P4 上自适应参数 p（列表 T1 的目标大小）随虚拟时间变化的曲线。缓存大小为 32768 页。页大小为 512 字节。

## VI. 结论（Conclusions）

我们回顾了近来的多种缓存替换算法，即 LRU-2、2Q、LRFU、LIRS。这些算法的性能决定性地依赖于各自的可调参数。因此，不存在任何一条普适的经验法则可以用来*先验*地选定这些算法的可调参数。此外，我们证明了 LRU-2 与 LRFU 的计算开销使它们在实践中吸引力下降。

我们提出了一种新的缓存替换策略 ARC，它是在线且自调优的。我们用实验证明了 ARC 能动态适应给定负载；证明了对每种负载和缓存大小，ARC 与对参数 p 做最优离线选择的 FRC_p 表现相当（有时甚至更好）；类似地，我们还证明了在线运行的 ARC 与 LRU-2、2Q、LRFU、LIRS 表现相当——即便这些算法对各自的调优参数使用最优离线取值；证明了当 2Q 被强制在线运行并使用「合理」的可调参数取值时，ARC 优于 2Q；证明了即便在 MQ 专为其设计的领域内，ARC 的性能也与 MQ 相当且常常更好；而且与 MQ 相比，ARC 对更宽的负载范围保持稳健，开销也更小；证明了 ARC 的开销与 LRU 相当，因而是低开销策略；论证了 ARC 具有抗扫描性。最后也是最重要的，我们证明了 ARC 在众多不同负载和各种不同缓存大小下几乎一致地显著优于 LRU。

我们的结果表明，通过在缓存替换策略中引入自适应，现代缓存仍有可观的性能提升空间。我们希望缓存设计者能认真考虑把 ARC 作为 LRU 的一个合适替代。

## 尾注（Endnotes）

[^1]: 我们对*通用（universal）*一词的使用，受数据压缩 [11] 中类似用法的启发：在那里，一个编码方案被称为通用的，如果——即便对生成字符串的信源一无所知——它对给定字符串的渐近压缩效果与一个知道生成信源统计特性的编码方案一样好。
[^2]: 我们使用法律上严谨的说法「SPC1 like（类 SPC1）」：按照该基准的规范，若要使用「SPC1」这一名称，我们还必须同时引用此处并不关心的其他性能数字。

[^3]: 由于极大的开销和数值不稳定性，我们未能对 ConCat、Merge(P) 等更大的轨迹以及超过 512 MB 的更大缓存大小模拟 LRFU 和 LRU-2。

## 致谢（Acknowledgment）

我们感谢 Jai Menon 坚持「缓存替换策略仍可改进」这一逆势观点。第二作者感谢他的主管 Moidin Mohiuddin 与 Bill Tetzlaff 在这项工作期间的持续支持与鼓励。我们感谢 Brent Beardsley、Pawan Goyal、Robert Morris、William Tetzlaff、Renu Tewari 与 Honesty Young 的宝贵讨论与建议。我们感谢 Bruce McNutt 与 Renu Tewari 提供 SPC1 轨迹，感谢 Windsor Hsu 提供轨迹 P1 至 P14，感谢 Ruth Azevedo 提供轨迹 DS1，感谢 Gerhard Weikum 提供 CODASYL 轨迹，感谢 Ken Bates 与 Bruce McNutt 提供轨迹 S1–S3，感谢 Song Jiang 分享他的 LIRS 模拟器，感谢 Sang Lyul Min 与 Donghee Lee 分享他们的 LRFU 模拟器以及表 IV 中报告的多项数字。我们还要感谢我们的 FAST shepherd Peter Chen 以及匿名审稿人提出的大幅改进本文的宝贵建议。

## 参考文献（References）

> - [1] J. Z. Teng and R. A. Gumaer, "Managing IBM database 2 buffers to maximize performance," IBM Sys. J., vol. 23, no. 2, pp. 211–218, 1984.
> - [2] P. Cao and S. Irani, "Cost-aware WWW proxy caching algorithms," in Proc. USENIX Symp. Internet Technologies and Systems, Monterey, CA, 1997.
> - [3] L. Degenaro, A. Iyengar, I. Lipkind, and I. Rouvellou, "A middleware system which intelligently caches query results," in Middleware 2000, vol. LNCS 1795, pp. 24–44, 2000.
> - [4] J. D. Gee, M. D. Hill, D. N. Pnevmatikatos, and A. J. Smith, "Cache performance of the SPEC benchmark suite," Tech. Rep. CS-TR-1991-1049, University of California, Berkeley, 1991.
> - [5] M. N. Nelson, B. B. Welch, and J. K. Ousterhout, "Caching in the Sprite network file system," ACM Transactions on Computer Systems, vol. 6, no. 1, pp. 134–154, 1988.
> - [6] A. J. Smith, "Disk cache-miss ratio analysis and design considerations," ACM Trans. Computer Systems, vol. 3, no. 3, pp. 161–203, 1985.
> - [7] P. M. Chen, E. L. Lee, G. A. Gibson, R. H. Katz, and D. A. Patterson, "RAID: High-performance, reliable secondary storage," ACM Computing Surveys, vol. 26, no. 2, pp. 145–185, 1994.
> - [8] M. J. Bach, The Design of the UNIX Operating System. Englewood Cliffs, NJ: Prentice-Hall, 1986.
> - [9] J. L. Bentley, D. D. Sleator, R. E. Tarjan, and V. K. Wei, "A locally adaptive data compression scheme," Comm. ACM, vol. 29, no. 4, pp. 320–330, 1986.
> - [10] D. D. Sleator and R. E. Tarjan, "Amortized efficiency of list update and paging rules," Comm. ACM, vol. 28, no. 2, pp. 202–208, 1985.
> - [11] J. Ziv and A. Lempel, "A universal algorithm for sequential data compression," IEEE Trans. Inform. Theory, vol. 23, no. 3, pp. 337–343, 1977.
> - [12] L. A. Belady, "A study of replacement algorithms for virtual storage computers," IBM Sys. J., vol. 5, no. 2, pp. 78–101, 1966.
> - [13] R. L. Mattson, J. Gecsei, D. R. Slutz, and I. L. Traiger, "Evaluation techniques for storage hierarchies," IBM Sys. J., vol. 9, no. 2, pp. 78–117, 1970.
> - [14] P. J. Denning, "Working sets past and present," IEEE Trans. Software Engineeing, vol. SE-6, no. 1, pp. 64–84, 1980.
> - [15] W. R. Carr and J. L. Hennessy, "WSClock – a simple and effective algorithm for virtual memory management," in Proc. Eighth Symp. Operating System Principles, pp. 87–95, 1981.
> - [16] J. E. G. Coffman and P. J. Denning, Operating Systems Theory. Englewood Cliffs, NJ: Prentice-Hall, 1973.
> - [17] A. V. Aho, P. J. Denning, and J. D. Ullman, "Principles of optimal page replacement," J. ACM, vol. 18, no. 1, pp. 80–93, 1971.
> - [18] E. J. O'Neil, P. E. O'Neil, and G. Weikum, "The LRU-K page replacement algorithm for database disk buffering," in Proc. ACM SIGMOD Conf., pp. 297–306, 1993.
> - [19] E. J. O'Neil, P. E. O'Neil, and G. Weikum, "An optimality proof of the LRU-K page replacement algorithm," J. ACM, vol. 46, no. 1, pp. 92–112, 1999.
> - [20] T. Johnson and D. Shasha, "2Q: A low overhead high performance buffer management replacement algorithm," in Proc. VLDB Conf., pp. 297–306, 1994.
> - [21] S. Jiang and X. Zhang, "LIRS: An efficient low inter-reference recency set replacement policy to improve buffer cache performance," in Proc. ACM SIGMETRICS Conf., 2002.
> - [22] J. T. Robinson and M. V. Devarakonda, "Data cache management using frequency-based replacement," in Proc. ACM SIGMETRICS Conf., pp. 134–142, 1990.
> - [23] D. Lee, J. Choi, J.-H. Kim, S. H. Noh, S. L. Min, Y. Cho, and C. S. Kim, "LRFU: A spectrum of policies that subsumes the least recently used and least frequently used policies," IEEE Trans. Computers, vol. 50, no. 12, pp. 1352–1360, 2001.
> - [24] D. Lee, J. Choi, J.-H. Kim, S. H. Noh, S. L. Min, Y. Cho, and C. S. Kim, "On the existence of a spectrum of policies that subsumes the least recently used (LRU) and least frequently used (LFU) policies," in Proc. ACM SIGMETRICS Conf., pp. 134–143, 1999.
> - [25] Y. Zhou and J. F. Philbin, "The multi-queue replacement algorithm for second level buffer caches," in Proc. USENIX Annual Tech. Conf. (USENIX 2001), Boston, MA, pp. 91–104, June 2001.
> - [26] R. B. Gramacy, M. K. Warmuth, S. A. Brandt, and I. Ari, "Adaptive caching by refetching," in NIPS, 2002.
> - [27] I. Ari, A. Amer, R. Gramarcy, E. Miller, S. Brandt, and D. Long, "ACME: Adaptive caching using multiple experts," in Proceedings of the Workshop on Distributed Data and Structures (WDAS), Carleton Scientific, 2002.
> - [28] T. M. Wong and J. Wilkes, "My cache or yours? making storage more exclusive," in Proc. USENIX Annual Tech. Conf. (USENIX 2002), Monterey, CA, pp. 161–175, June 2002.
> - [29] W. W. Hsu, A. J. Smith, and H. C. Young, "The automatic improvement of locality in storage systems." Tech. Rep., Computer Science Division, Univ. California, Berkeley, Nov. 2001.
> - [30] W. W. Hsu, A. J. Smith, and H. C. Young, "Characteristics of I/O traffic in personal computer and server workloads." Tech. Rep., Computer Science Division, Univ. California, Berkeley, July 2001.
> - [31] B. McNutt and S. A. Johnson, "A standard test of I/O cache," in Proc. the Computer Measurements Group's 2001 International Conference, 2001.
> - [32] S. A. Johnson, B. McNutt, and R. Reich, "The making of a standard benchmark for open system storage," J. Comput. Resource Management, no. 101, pp. 26–32, Winter 2001.
> - [33] B. McNutt, The Fractal Structure of Data Reference: Applications to the Memory Hierarchy. Boston, MA: Kluwer Academic Publishers, 2000.
