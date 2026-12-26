# -*- coding: utf-8 -*-
"""通用 md 中转稿 -> xlsx 客户开发工作表生成器（三市场复用）。

用法: py md2xlsx_all.py <md路径> <xlsx输出路径> <市场名>
解析规则:
  - "## 一、主表"        -> sheet「全部品种」
  - "## 品种：X"          -> sheet「X」
  - "## 贸易商附表"       -> sheet「贸易商附表」
  - "## 说明与数据源"/"## 说明" -> sheet「说明与数据源」
  - 每个 section 内第一张管道表 = 表头行 + 数据行
"""
import re
import sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

MD, OUT, MARKET = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(MD, encoding="utf-8").read()

SECTION_RE = re.compile(r"^## (.+)$", re.M)
matches = list(SECTION_RE.finditer(text))
sections = []
for i, m in enumerate(matches):
    title = m.group(1).strip()
    start = m.end()
    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
    body = text[start:end]
    tables = []
    cur = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            cur.append(cells)
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    sections.append((title, tables))

def sheet_name(title):
    if title.startswith("一、主表"):
        return "全部品种"
    if title.startswith("品种："):
        return title.replace("品种：", "")[:31]
    if title.startswith("贸易商附表"):
        return "贸易商附表"
    if title.startswith("说明"):
        return "说明与数据源"
    return title[:31]

header_fill = PatternFill("solid", fgColor="1F4E79")
header_font = Font(bold=True, color="FFFFFF", size=11)
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
MAIN_WIDTHS = [8, 14, 26, 42, 13, 46, 36, 50]

wb = openpyxl.Workbook()
wb.remove(wb.active)


def to_number(v):
    """年需求量列：纯数字字符串转 float，其余保留文本（便于排序）。"""
    s = str(v).strip().replace(",", "")
    try:
        f = float(s)
        return int(f) if f == int(f) else f
    except ValueError:
        return v


def est_height(ws, ncol, widths, base=15, minh=18):
    """按各列内容长度估算最适行高（wrap_text 下防截断，Excel 上限 409）。"""
    for row in ws.iter_rows(min_row=2):
        lines = 1
        for c in row[:ncol]:
            text = str(c.value or "")
            w = widths[min(c.column - 1, len(widths) - 1)]
            n = max(1, -(-len(text) // max(int(w) - 2, 4)))
            lines = max(lines, n)
        ws.row_dimensions[row[0].row].height = max(minh, min(base * lines, 409))

summary = []
for title, tables in sections:
    name = sheet_name(title)
    for tbl in tables:
        if not tbl:
            continue
        ws = wb.create_sheet(name)
        for row in tbl:
            ws.append(row)
        ncol = len(tbl[0])
        for c in ws[1]:
            c.fill = header_fill
            c.font = header_font
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = border
        if name == "说明与数据源":
            ws.column_dimensions["A"].width = 18
            ws.column_dimensions["B"].width = 100
            ws["A1"].font = Font(bold=True, size=13)
        else:
            # sheet2 起列宽统一为 sheet1（全部品种）口径
            widths = MAIN_WIDTHS[:ncol]
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = w
            ws.freeze_panes = "A2"
            ws.row_dimensions[1].height = 30
            if ws.max_row > 1:
                ws.auto_filter.ref = f"A1:{get_column_letter(ncol)}{ws.max_row}"
            if ncol == 8:
                for r in range(2, ws.max_row + 1):
                    ws.cell(r, 5).value = to_number(ws.cell(r, 5).value)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                c.border = border
            if any("P1" in str(c.value or "") for c in row):
                for c in row:
                    c.fill = PatternFill("solid", fgColor="FFF2CC")
        # 行高按内容自适应到最适
        if name == "说明与数据源":
            est_height(ws, 2, [18, 100])
        else:
            est_height(ws, ncol, MAIN_WIDTHS[:ncol])
        summary.append((name, ws.max_row - 1, ncol))

wb.save(OUT)
print("SAVED:", OUT)
for name, rows, ncol in summary:
    print(f"  sheet={name} data_rows={rows} cols={ncol}")
