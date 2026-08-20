# 复核规则（复核代理必读）

你复核的是 `notes/` 某份英文 PDF 与 `notes-zh/<slug>/<slug>.md` 译文的对应质量。**只写复核报告，不修改任何现有文件。**所有路径相对仓库根 `/home/chq/Desktop/bustub-private`。

## 流程

1. 先读 `notes-zh/_meta/RULES.md` 与 `notes-zh/_meta/GLOSSARY.md`——它们是判定标准。
2. 用 Read 分段读原 PDF（pages 参数，每次 2~3 页），同时读 md 对应部分，逐节比对：每一段原文都应有对应译文，无漏段、漏句、漏列表项，无擅自增删或调序（RULES 允许的页眉页脚丢弃、浮动图就近摆放除外）。
3. 图片：对照 PDF 中每一张图/表/截图，确认 md 在对应位置引用了 `images/` 下的裁图、裁剪完整（用 Read 打开图片核验）、图注已译；同时确认 md 没有引用多余或张冠李戴的图。转录为 Markdown 表格/代码块的原图属 RULES 允许（简单表格、纯文本代码框），核对转录内容即可。
4. 代码与公式：代码块、SQL、行内公式与记号逐字符比对（以 PDF 视觉为准，不以提取文本为准）。
5. 术语：抽查是否遵守 GLOSSARY 与首现「中文（English）」惯例、同一术语全篇一致。

## 判定

- major：漏译整段或整个列表项；语义错译或颠倒；图缺失、张冠李戴或裁损；代码/公式/数字与原文不符；术语冲突导致误解。
- minor：个别词欠准；首现未括注英文；图注不准；语句别扭但语义正确。
- nit：标点、空格、风格细节。
- 每条 finding 必须给证据：原文英文短引 + 现译短引 + 建议改法；拿不准就置 `"uncertain": true`，不要拔高严重度。禁止无证据的泛化评论。
- 原文本身的笔误不算问题（各篇 `.status.json` 的 issues 已记录处理方式，可参考，不必复述）。
- 浮动图放在引用段落边界、下划线强调转粗体、事务/时间戳记号用行内代码，均为既定约定，不算问题。

## 输出

写 `notes-zh/<slug>/.review.json`（UTF-8 JSON）：

```json
{"verdict": "pass|issues", "pages_checked": N, "figures_checked": M,
 "findings": [{"severity": "major|minor|nit", "page": N, "md_loc": "行号或节名",
               "issue": "一句话", "evidence_en": "…", "current_zh": "…",
               "suggest": "…", "uncertain": false}]}
```

返回文本 ≤ 10 行：verdict、各级 finding 数、最重要的 1~3 条。不要在返回文本里展开全部细节，也不要粘贴大段译文。
