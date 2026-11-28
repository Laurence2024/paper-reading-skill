#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
crop_figures.py - 从 PDF 全页渲染 PNG 中裁切出"图+图注"，去除页眉、正文段落、页脚。

工作原理：
  1. 解析 workbuddy-pdf 的 structure JSON，定位每个 "Figure N" 图注的精确坐标
  2. 检测图注延续块（以 "A)" "B)" 等 panel 标签开头的紧邻 block）
  3. 裁切区域 = [页眉下方, 图注结束后第一个正文段落开始处]
  4. 无图注的纯图页面（如机制总图）用固定比例处理（顶部正文 ~41% 结束，底部页脚 ~6% 开始）

用法：
  python crop_figures.py <structure_json> <png_pages_dir> <output_dir> [--dpi 200]

参数：
  structure_json  workbuddy-pdf -f structure --json 的输出文件路径
  png_pages_dir   workbuddy-pdf -f png --dpi <N> 的输出目录（含 page-XXXX.png）
  output_dir      裁切后图片输出目录
  --dpi N         渲染 DPI（默认 200，需与全页渲染时使用的 DPI 一致）

输出：
  output_dir/figN_cropped.png  （N 为 Figure 编号）

依赖：
  - Python 3.x（仅使用标准库：json, re, os, ctypes, sys, argparse）
  - Windows GDI+（gdiplus.dll，系统自带）
"""
import argparse
import ctypes
import json
import os
import re
import sys


# ============================================================================
# 1. 解析 structure JSON，定位图表裁切区域
# ============================================================================

def parse_structure(struct_path):
    """解析 workbuddy-pdf structure JSON，返回所有文本块列表。"""
    with open(struct_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_blocks = []
    for section in data.get("sections", []):
        sec_page = section.get("page", {})
        page_w = sec_page.get("width_points", 595.28)
        page_h = sec_page.get("height_points", 782.36)
        for block in section.get("blocks", []):
            src = block.get("source", {})
            page = src.get("page", -1)
            box = src.get("box", {})
            text = block.get("text", "")
            role = block.get("role", "")
            btype = block.get("type", "")
            if page >= 0 and box and "y" in box:
                all_blocks.append({
                    "page": page,
                    "page_w": page_w,
                    "page_h": page_h,
                    "x": box.get("x", 0),
                    "y": box["y"],
                    "w": box.get("width", 0),
                    "h": box.get("height", 0),
                    "y_end": box["y"] + box.get("height", 0),
                    "text": text,
                    "role": role,
                    "type": btype,
                })
    return all_blocks


PANEL_LABEL_RE = re.compile(r"^\s*\(?[A-Z]\)")
FIGURE_RE = re.compile(r"Figure \d")


def find_figure_legends(all_blocks):
    """找出所有以 'Figure N' 开头的图注块，返回 [(page, figure_num, legend_block), ...]。"""
    legends = []
    for b in all_blocks:
        t = b["text"].strip()[:20]
        m = FIGURE_RE.match(t)
        if m:
            # 提取 Figure 编号
            num_match = re.match(r"Figure (\d+)", t)
            fig_num = int(num_match.group(1)) if num_match else None
            legends.append((b["page"], fig_num, b))
    return legends


def compute_crop_region(legend, page_blocks, page_h):
    """
    根据图注块计算裁切区域（单位：PDF points）。
    返回 (crop_top_pt, crop_bottom_pt)。
    """
    legend_y = legend["y"]
    legend_y_end = legend["y_end"]

    # --- cropTop: 页眉下方（55pt），跳过顶部正文延续 ---
    crop_top = 55  # 页眉下方
    for b in page_blocks:
        if b["y"] <= crop_top:
            continue
        if b["y"] >= legend_y - 30:
            break
        # 跳过顶部两栏正文段落（从上一页延续过来的正文）
        if b.get("role") == "body" and len(b["text"]) > 50 and not FIGURE_RE.match(b["text"].strip()[:20]):
            crop_top = max(crop_top, b["y_end"] + 2)

    # --- 检测图注延续块（以 "A)" "B)" 等 panel 标签开头，紧邻图注之后） ---
    legend_full_end = legend_y_end
    prev_end = legend_y_end
    for b in page_blocks:
        if b["y"] > legend_y_end and b.get("role") == "body" and not FIGURE_RE.match(b["text"].strip()[:20]):
            gap = b["y"] - prev_end
            if gap < 15 and PANEL_LABEL_RE.match(b["text"].strip()):
                legend_full_end = b["y_end"]
                prev_end = b["y_end"]
            elif gap < 8 and len(b["text"]) < 200:
                # 紧邻延续，可能是图注的一部分
                legend_full_end = b["y_end"]
                prev_end = b["y_end"]
            else:
                break

    # --- cropBottom: 图注结束后第一个正文段落开始处；若无正文则图注结束+5pt ---
    crop_bottom = legend_full_end + 5
    for b in page_blocks:
        if b["y"] > legend_full_end + 3 and b.get("role") == "body" and len(b["text"]) > 50:
            if not FIGURE_RE.match(b["text"].strip()[:20]) and not PANEL_LABEL_RE.match(b["text"].strip()):
                crop_bottom = b["y"]
                break

    # 确保裁切区域有效
    crop_top = max(crop_top, 30)
    if crop_bottom <= legend_full_end:
        crop_bottom = min(page_h, legend_full_end + 5)
    if crop_bottom <= crop_top:
        crop_bottom = min(page_h, legend_full_end + 5)

    return crop_top, crop_bottom


# ============================================================================
# 2. GDI+ 裁切图片（Windows 标准库方案，无需 PIL/PyMuPDF/numpy）
# ============================================================================

class GdiplusStartupInput(ctypes.Structure):
    _fields_ = [("GdiplusVersion", ctypes.c_uint32), ("DebugEventCallback", ctypes.c_void_p),
                ("SuppressBackgroundThread", ctypes.c_int), ("SuppressExternalCodecs", ctypes.c_int)]


class Rect(ctypes.Structure):
    _fields_ = [("X", ctypes.c_int), ("Y", ctypes.c_int), ("Width", ctypes.c_int), ("Height", ctypes.c_int)]


class BitmapData(ctypes.Structure):
    _fields_ = [("Width", ctypes.c_uint), ("Height", ctypes.c_uint), ("Stride", ctypes.c_int),
                ("PixelFormat", ctypes.c_int), ("Scan0", ctypes.c_void_p), ("Reserved", ctypes.c_void_p)]


class CLSID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_uint32), ("Data2", ctypes.c_uint16), ("Data3", ctypes.c_uint16),
                ("Data4", ctypes.c_ubyte * 8)]


def setup_gdiplus():
    """初始化 GDI+，返回 (gdiplus_dll, token)。"""
    gdiplus = ctypes.WinDLL("gdiplus")
    gdiplus.GdiplusStartup.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(GdiplusStartupInput), ctypes.c_void_p]
    gdiplus.GdiplusStartup.restype = ctypes.c_int
    gdiplus.GdiplusShutdown.argtypes = [ctypes.c_void_p]
    gdiplus.GdipCreateBitmapFromFile.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_void_p)]
    gdiplus.GdipCreateBitmapFromFile.restype = ctypes.c_int
    gdiplus.GdipGetImageWidth.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    gdiplus.GdipGetImageWidth.restype = ctypes.c_int
    gdiplus.GdipGetImageHeight.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    gdiplus.GdipGetImageHeight.restype = ctypes.c_int
    gdiplus.GdipBitmapLockBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.POINTER(BitmapData)]
    gdiplus.GdipBitmapLockBits.restype = ctypes.c_int
    gdiplus.GdipBitmapUnlockBits.argtypes = [ctypes.c_void_p, ctypes.POINTER(BitmapData)]
    gdiplus.GdipBitmapUnlockBits.restype = ctypes.c_int
    gdiplus.GdipCreateBitmapFromScan0.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    gdiplus.GdipCreateBitmapFromScan0.restype = ctypes.c_int
    gdiplus.GdipSaveImageToFile.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.POINTER(CLSID), ctypes.c_void_p]
    gdiplus.GdipSaveImageToFile.restype = ctypes.c_int
    gdiplus.GdipDisposeImage.argtypes = [ctypes.c_void_p]
    gdiplus.GdipDisposeImage.restype = ctypes.c_int

    token = ctypes.c_void_p()
    si = GdiplusStartupInput()
    si.GdiplusVersion = 1
    status = gdiplus.GdiplusStartup(ctypes.byref(token), ctypes.byref(si), None)
    if status != 0:
        print(f"ERROR: GdiplusStartup failed: {status}", file=sys.stderr)
        sys.exit(1)
    return gdiplus, token


# PNG 编码器 CLSID
PNG_CLSID = CLSID()
PNG_CLSID.Data1 = 0x557CF406
PNG_CLSID.Data2 = 0x1A04
PNG_CLSID.Data3 = 0x11D3
PNG_CLSID.Data4 = (ctypes.c_ubyte * 8)(0x9A, 0x73, 0x00, 0x00, 0xF8, 0x1E, 0xF3, 0x2E)

PixelFormat24bppRGB = 0x0021808
ImageLockModeRead = 1


def crop_and_save(gdiplus, src_png_path, crop_top_px, crop_bottom_px, out_path):
    """加载 PNG，裁切 [crop_top_px, crop_bottom_px) 区域，保存为 PNG。"""
    bmp = ctypes.c_void_p()
    st = gdiplus.GdipCreateBitmapFromFile(src_png_path, ctypes.byref(bmp))
    if st != 0:
        print(f"  ERROR: Load failed: {st}", file=sys.stderr)
        return False
    w = ctypes.c_uint32()
    h = ctypes.c_uint32()
    gdiplus.GdipGetImageWidth(bmp, ctypes.byref(w))
    gdiplus.GdipGetImageHeight(bmp, ctypes.byref(h))
    W, H = w.value, h.value

    rect = Rect(0, 0, W, H)
    bd = BitmapData()
    st = gdiplus.GdipBitmapLockBits(bmp, ctypes.byref(rect), ImageLockModeRead, PixelFormat24bppRGB, ctypes.byref(bd))
    if st != 0:
        print(f"  ERROR: LockBits failed: {st}", file=sys.stderr)
        gdiplus.GdipDisposeImage(bmp)
        return False
    stride = bd.Stride
    buf = ctypes.string_at(bd.Scan0, stride * H)
    gdiplus.GdipBitmapUnlockBits(bmp, ctypes.byref(bd))

    cropHeight = crop_bottom_px - crop_top_px
    if cropHeight <= 0 or crop_top_px < 0 or crop_bottom_px > H:
        print(f"  ERROR: Invalid crop: top={crop_top_px} bottom={crop_bottom_px} H={H}", file=sys.stderr)
        gdiplus.GdipDisposeImage(bmp)
        return False

    bpp = 3
    aligned_stride = (W * bpp + 3) & ~3
    row_bytes = W * bpp
    cropped = bytearray(cropHeight * aligned_stride)
    for i in range(cropHeight):
        src_off = (crop_top_px + i) * stride
        cropped[i * aligned_stride: i * aligned_stride + row_bytes] = buf[src_off: src_off + row_bytes]
    buf_type = ctypes.c_ubyte * len(cropped)
    buf_c = buf_type.from_buffer(cropped)
    newBmp = ctypes.c_void_p()
    st = gdiplus.GdipCreateBitmapFromScan0(W, cropHeight, aligned_stride, PixelFormat24bppRGB,
                                           ctypes.cast(buf_c, ctypes.c_void_p), ctypes.byref(newBmp))
    if st != 0:
        print(f"  ERROR: CreateBitmap failed: {st}", file=sys.stderr)
        gdiplus.GdipDisposeImage(bmp)
        return False
    st = gdiplus.GdipSaveImageToFile(newBmp, out_path, ctypes.byref(PNG_CLSID), None)
    if st != 0:
        print(f"  ERROR: Save failed: {st}", file=sys.stderr)
        result = False
    else:
        print(f"  Saved: {out_path} ({W}x{cropHeight})")
        result = True
    gdiplus.GdipDisposeImage(newBmp)
    gdiplus.GdipDisposeImage(bmp)
    return result


# ============================================================================
# 3. 主流程
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="从 PDF 全页渲染 PNG 中裁切出'图+图注'")
    parser.add_argument("structure_json", help="workbuddy-pdf -f structure --json 的输出路径")
    parser.add_argument("png_pages_dir", help="全页渲染 PNG 目录（含 page-XXXX.png）")
    parser.add_argument("output_dir", help="裁切后图片输出目录")
    parser.add_argument("--dpi", type=int, default=200, help="渲染 DPI（默认 200，需与全页渲染一致）")
    parser.add_argument("--pure-figure-pages", default="",
                        help="手动指定无图注的纯图页（机制总图等），格式: page_idx:fig_num（0-based页码），"
                             "多页用逗号分隔。例: '11:7' 表示 PDF 第12页(0-based=11)是 Figure 7")
    args = parser.parse_args()

    dpi_scale = args.dpi / 72.0

    # 解析 structure JSON
    print(f"解析 structure JSON: {args.structure_json}")
    all_blocks = parse_structure(args.structure_json)
    print(f"  共 {len(all_blocks)} 个文本块")

    # 找出所有 Figure 图注
    legends = find_figure_legends(all_blocks)
    print(f"\n找到 {len(legends)} 个 Figure 图注:")
    for page, fig_num, leg in legends:
        print(f"  Figure {fig_num} (page {page}): y={leg['y']:.1f}-{leg['y_end']:.1f} | {leg['text'][:60]}")

    # 计算每个有图注的页面的裁切区域
    figure_crop = {}  # page -> (crop_top_px, crop_bottom_px)
    figure_pages = set()  # 有图注的页面集合
    for page, fig_num, leg in legends:
        page_blocks = sorted([b for b in all_blocks if b["page"] == page], key=lambda b: b["y"])
        page_h = leg["page_h"]
        crop_top_pt, crop_bottom_pt = compute_crop_region(leg, page_blocks, page_h)
        crop_top_px = int(crop_top_pt * dpi_scale)
        crop_bottom_px = int(crop_bottom_pt * dpi_scale)
        figure_crop[page] = (crop_top_px, crop_bottom_px, fig_num)
        figure_pages.add(page)
        print(f"\nFigure {fig_num} (page {page}): crop=[top={crop_top_pt:.1f}pt({crop_top_px}px), bottom={crop_bottom_pt:.1f}pt({crop_bottom_px}px)]")

    # 解析手动指定的纯图页参数（机制总图等无图注的全页图像）
    no_legend_figure_pages = {}  # page -> fig_num
    if args.pure_figure_pages:
        for item in args.pure_figure_pages.split(","):
            item = item.strip()
            if ":" in item:
                parts = item.split(":")
                try:
                    pg = int(parts[0])
                    fn = int(parts[1])
                    no_legend_figure_pages[pg] = fn
                    print(f"\n[纯图页-手动指定] page {pg}: Figure {fn}")
                except ValueError:
                    print(f"  WARNING: 无法解析 '{item}'，应为 page_idx:fig_num 格式", file=sys.stderr)

    # 提示无图注但可能含图的页面（不自动裁切，供调用者确认后手动指定）
    png_files = sorted([f for f in os.listdir(args.png_pages_dir) if re.match(r"page-\d+\.png", f)])
    unhandled_no_text_pages = []
    for png_file in png_files:
        m = re.match(r"page-(\d+)\.png", png_file)
        if not m:
            continue
        page_idx = int(m.group(1)) - 1  # 0-based
        if page_idx in figure_pages or page_idx in no_legend_figure_pages:
            continue
        page_blocks = [b for b in all_blocks if b["page"] == page_idx]
        real_content = [b for b in page_blocks if len(b["text"]) > 30]
        if len(real_content) == 0:
            unhandled_no_text_pages.append(page_idx)
    if unhandled_no_text_pages:
        print(f"\n[提示] 以下页面无文本块（可能是纯图页/机制图），未自动裁切:")
        for pg in unhandled_no_text_pages:
            print(f"  page {pg} (page-{pg+1:04d}.png) - 如需裁切，用 --pure-figure-pages {pg}:<fig_num> 指定")
        print("  建议用 ViewImage 查看这些页面，确认是否为图表页后再指定")

    # 初始化 GDI+
    print("\n初始化 GDI+...")
    gdiplus, token = setup_gdiplus()

    os.makedirs(args.output_dir, exist_ok=True)

    success_count = 0
    fail_count = 0

    # 裁切有图注的页面
    for page, (crop_top_px, crop_bottom_px, fig_num) in figure_crop.items():
        png_file = f"page-{page + 1:04d}.png"
        src_path = os.path.join(args.png_pages_dir, png_file)
        out_path = os.path.join(args.output_dir, f"fig{fig_num}_cropped.png")
        print(f"\n=== Figure {fig_num} (page {page}) ===")
        if not os.path.exists(src_path):
            print(f"  ERROR: PNG not found: {src_path}", file=sys.stderr)
            fail_count += 1
            continue
        if crop_and_save(gdiplus, src_path, crop_top_px, crop_bottom_px, out_path):
            success_count += 1
        else:
            fail_count += 1

    # 裁切无图注的纯图页面（固定比例：顶部 41% 正文结束，底部 94% 页脚开始前）
    for page, fig_num in no_legend_figure_pages.items():
        png_file = f"page-{page + 1:04d}.png"
        src_path = os.path.join(args.png_pages_dir, png_file)
        out_path = os.path.join(args.output_dir, f"fig{fig_num}_cropped.png")
        print(f"\n=== Figure {fig_num} (page {page}, 纯图页) ===")
        if not os.path.exists(src_path):
            print(f"  ERROR: PNG not found: {src_path}", file=sys.stderr)
            fail_count += 1
            continue
        # 先获取图片高度
        bmp = ctypes.c_void_p()
        st = gdiplus.GdipCreateBitmapFromFile(src_path, ctypes.byref(bmp))
        if st != 0:
            print(f"  ERROR: Load failed: {st}", file=sys.stderr)
            fail_count += 1
            continue
        h = ctypes.c_uint32()
        gdiplus.GdipGetImageHeight(bmp, ctypes.byref(h))
        H = h.value
        gdiplus.GdipDisposeImage(bmp)
        crop_top_px = int(H * 0.41)
        crop_bottom_px = int(H * 0.94)
        print(f"  固定比例裁切: crop=[top={crop_top_px}, bottom={crop_bottom_px}] (H={H})")
        if crop_and_save(gdiplus, src_path, crop_top_px, crop_bottom_px, out_path):
            success_count += 1
        else:
            fail_count += 1

    gdiplus.GdiplusShutdown(token)

    print(f"\n=== 完成: 成功 {success_count} 张, 失败 {fail_count} 张 ===")
    print(f"\n输出目录: {args.output_dir}")
    print("\n注意: 裁切结果需用 ViewImage 验证以下要点:")
    print("  - 面板字母 (A/B/C/D) 完整可见")
    print("  - 坐标轴标签和刻度值可见")
    print("  - 图注 (Figure legend) 完整")
    print("  - 无正文段落残留")
    print("  - 无页眉/页脚残留")
    print("  - 无图顶部被裁切（panel 标签完整）")
    print("\n如裁切不理想，可手动调整:")
    print("  1. 有图注页面: 调整 compute_crop_region() 中的阈值")
    print("  2. 纯图页: 调整固定比例 0.41/0.94")


if __name__ == "__main__":
    main()
