# -*- coding: utf-8 -*-
"""PDF 逐页渲染为 PNG 并报告页数/页尺寸（版式验收与参考文件测绘用）

用法:
    python pdf2png.py <pdf_path> [out_dir] [dpi]

输出:
    <out_dir>/p1.png, p2.png, ... （默认 out_dir = <pdf 同目录>/<pdf 文件名>_pages/）
    并打印 PAGES / 每页宽高（pt）

参考文件（如东泰双氯芬酸钠 MSDS）可能是整页扫描图、pdfplumber 提不出文字，
必须用本脚本渲染后逐页目视读版式；logo 裁切也用渲染图 + pdfplumber page.crop()。
"""
import os
import sys

try:
    import pdfplumber  # noqa: F401
except ImportError:
    sys.path.insert(0, r'C:\Users\Jerry Smith\.workbuddy\binaries\python\envs\default\Lib\site-packages')
    import pdfplumber


def main():
    if len(sys.argv) < 2:
        print("usage: python pdf2png.py <pdf_path> [out_dir] [dpi]")
        sys.exit(1)
    pdf_path = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(pdf_path)),
        os.path.splitext(os.path.basename(pdf_path))[0] + "_pages")
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    os.makedirs(out_dir, exist_ok=True)

    with pdfplumber.open(pdf_path) as pdf:
        print("PAGES:", len(pdf.pages))
        for i, pg in enumerate(pdf.pages):
            txt = (pg.extract_text() or "").strip()
            out = os.path.join(out_dir, "p%d.png" % (i + 1))
            pg.to_image(resolution=dpi).save(out)
            print("  p%-2d  %.1fx%.1f pt  chars=%-5d  -> %s"
                  % (i + 1, pg.width, pg.height, len(txt), out))


if __name__ == "__main__":
    main()
