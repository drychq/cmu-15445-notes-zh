#!/usr/bin/env python3
"""qa_check.py <docdir> — 检查单份翻译产物的完整性, 有问题退出码 2。"""
import os
import re
import sys

docdir = sys.argv[1].rstrip("/")
slug = os.path.basename(docdir)
md_path = os.path.join(docdir, slug + ".md")
problems, info = [], []

if not os.path.exists(md_path):
    print(f"FATAL: {md_path} 不存在")
    sys.exit(1)
text = open(md_path, encoding="utf-8").read()
if len(text) < 500:
    problems.append(f"md 过短: {len(text)} 字符")

imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
for p in imgs:
    if ".work" in p or "fig-candidates" in p:
        problems.append(f"图片引用了中间产物路径: {p}")
    if not os.path.exists(os.path.join(docdir, p)):
        problems.append(f"图片缺失: {p}")

imgdir = os.path.join(docdir, "images")
if os.path.isdir(imgdir):
    referenced = {os.path.normpath(p) for p in imgs}
    unused = [f for f in sorted(os.listdir(imgdir))
              if os.path.join("images", f) not in referenced]
    if unused:
        info.append("images/ 中未被引用: " + ", ".join(unused))

prose = re.sub(r"```.*?```", "", text, flags=re.S)
for line in prose.splitlines():
    s = line.strip()
    if s.startswith(("|", ">", "!", "    ")):
        continue
    if re.search(r"(?:\b[A-Za-z][A-Za-z'\-]*\b[ ,;:]+){15,}", s) \
            and not re.search(r"[一-鿿]", s):
        problems.append(f"疑似未翻译英文段: {s[:70]}…")

heads = re.findall(r"^#{1,4} .+", text, flags=re.M)
if not heads:
    problems.append("没有任何标题")
info.append(f"标题 {len(heads)} 个, 图片引用 {len(imgs)} 处, 正文 {len(text)} 字符")

for line in info:
    print("INFO:", line)
for line in problems:
    print("PROBLEM:", line)
print("qa_check:", "PASS" if not problems else "FAIL")
sys.exit(0 if not problems else 2)
