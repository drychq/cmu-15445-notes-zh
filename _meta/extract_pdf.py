#!/usr/bin/env python3
"""notes 翻译流水线的 PDF 提取助手。

用法:
  extract_pdf.py prep <pdf> <docdir>
      在 <docdir> 下生成:
        .work/pages/page-NN.png   整页渲染 (150dpi)
        .work/pages/page-NN.txt   整页提取文本 (校对用)
        .work/fig-candidates/pNN-candK.png + manifest.json  图形候选区裁图 (200dpi)
        images/  chunks 目录 (空, 供后续使用)
  extract_pdf.py crop <pdf> <page> <x0,y0,x1,y1> <out.png> [--frac] [--dpi N]
      按坐标裁图。--frac 表示坐标是页面宽高的 0~1 比例 (原点左上角);
      否则为 PDF 点坐标。默认 200 dpi。
"""
import json
import os
import sys

import fitz  # pymupdf

DPI_PAGE = 150
DPI_CROP = 200


def union(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def near(a, b, gap):
    return not (a[2] + gap < b[0] or b[2] + gap < a[0]
                or a[3] + gap < b[1] or b[3] + gap < a[1])


def cluster(rects, gap):
    rects = list(rects)
    for _ in range(60):
        out = []
        changed = False
        for r in rects:
            hit = None
            for i, o in enumerate(out):
                if near(o, r, gap):
                    hit = i
                    break
            if hit is None:
                out.append(r)
            else:
                out[hit] = union(out[hit], r)
                changed = True
        rects = out
        if not changed:
            break
    return rects


def page_candidates(page):
    """返回 (rect, contains_image) 列表: 嵌入图片 bbox + 矢量绘图聚类。"""
    W, H = page.rect.width, page.rect.height
    img_rects = []
    for info in page.get_image_info():
        x0, y0, x1, y1 = info["bbox"]
        w, h = x1 - x0, y1 - y0
        if w >= 18 and h >= 18 and w * h < 0.92 * W * H:
            img_rects.append((x0, y0, x1, y1))

    draw_rects = []
    for d in page.get_drawings():
        r = d["rect"]
        x0, y0, x1, y1 = min(r.x0, r.x1), min(r.y0, r.y1), max(r.x0, r.x1), max(r.y0, r.y1)
        w, h = x1 - x0, y1 - y0
        if w * h > 0.85 * W * H:
            continue  # 页面边框/整页背景
        if h < 2.5 and w > 0.5 * W:
            continue  # 章节标题/页脚下的横线
        if w < 2.5 and h > 0.5 * H:
            continue  # 竖排装饰线
        draw_rects.append((x0, y0, x1, y1))
    if len(draw_rects) > 4000:  # 极端情况下先按 4pt 网格去重
        draw_rects = list({tuple(round(v / 4) for v in r): r for r in draw_rects}.values())
    vec_clusters = [r for r in cluster(draw_rects, 12)
                    if (r[2] - r[0]) >= 45 and (r[3] - r[1]) >= 28]

    tagged = [(r, True) for r in img_rects] + [(r, False) for r in vec_clusters]
    merged = []
    for rect in cluster([t[0] for t in tagged], 15):
        has_img = any(near(rect, t[0], 0) for t in tagged if t[1])
        merged.append((rect, has_img))
    return merged


def prep(pdf_path, docdir):
    doc = fitz.open(pdf_path)
    pages_dir = os.path.join(docdir, ".work", "pages")
    figs_dir = os.path.join(docdir, ".work", "fig-candidates")
    for d in (pages_dir, figs_dir,
              os.path.join(docdir, ".work", "chunks"),
              os.path.join(docdir, "images")):
        os.makedirs(d, exist_ok=True)

    manifest = {"pdf": pdf_path, "pages": [], "candidates": []}
    for i, page in enumerate(doc):
        n = i + 1
        W, H = page.rect.width, page.rect.height
        manifest["pages"].append({"n": n, "width": round(W, 1), "height": round(H, 1)})
        page.get_pixmap(dpi=DPI_PAGE).save(os.path.join(pages_dir, f"page-{n:02d}.png"))
        with open(os.path.join(pages_dir, f"page-{n:02d}.txt"), "w", encoding="utf-8") as f:
            f.write(page.get_text("text"))

        cands = sorted(page_candidates(page), key=lambda t: (t[0][1], t[0][0]))
        for j, (r, has_img) in enumerate(cands, 1):
            pad = 6
            rc = fitz.Rect(max(0, r[0] - pad), max(0, r[1] - pad),
                           min(W, r[2] + pad), min(H, r[3] + pad))
            if rc.is_empty:
                continue
            name = f"p{n:02d}-cand{j}.png"
            pm = page.get_pixmap(dpi=DPI_CROP, clip=rc)
            pm.save(os.path.join(figs_dir, name))
            manifest["candidates"].append({
                "page": n, "file": name, "kind": "image" if has_img else "vector",
                "bbox_pt": [round(v, 1) for v in (rc.x0, rc.y0, rc.x1, rc.y1)],
                "frac": [round(rc.x0 / W, 3), round(rc.y0 / H, 3),
                         round(rc.x1 / W, 3), round(rc.y1 / H, 3)],
                "px": [pm.width, pm.height],
            })
    with open(os.path.join(figs_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"prep 完成: {doc.page_count} 页, {len(manifest['candidates'])} 个图形候选")


def crop(pdf_path, page_no, coords, out_png, frac=False, dpi=DPI_CROP):
    doc = fitz.open(pdf_path)
    page = doc[page_no - 1]
    x0, y0, x1, y1 = coords
    if frac:
        W, H = page.rect.width, page.rect.height
        x0, y0, x1, y1 = x0 * W, y0 * H, x1 * W, y1 * H
    rc = fitz.Rect(x0, y0, x1, y1) & page.rect
    if rc.is_empty:
        sys.exit("裁剪区域为空, 检查坐标")
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    pm = page.get_pixmap(dpi=dpi, clip=rc)
    pm.save(out_png)
    print(f"crop 完成: {out_png} ({pm.width}x{pm.height}px)")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2], sys.argv[3])
    elif cmd == "crop":
        args = [a for a in sys.argv[2:] if not a.startswith("--")]
        flags = [a for a in sys.argv[2:] if a.startswith("--")]
        dpi = DPI_CROP
        for f in flags:
            if f.startswith("--dpi"):
                dpi = int(f.split("=")[1]) if "=" in f else DPI_CROP
        coords = tuple(float(v) for v in args[2].split(","))
        crop(args[0], int(args[1]), coords, args[3], frac="--frac" in flags, dpi=dpi)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
