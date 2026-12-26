# -*- coding: utf-8 -*-
"""市场-品种容量汇总 xlsx 生成器（中转稿 → xlsx）｜dt-market-capacity-20261224 bundled 工具
用法：py md2xlsx_market_summary.py <中转稿md路径> <xlsx输出路径>
"""
import re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DRAFT = sys.argv[1] if len(sys.argv) > 1 else r"D:\同步文件小新20260627\东泰DSH20261212\dt项目梳理20261218\市场品种容量_中转稿_20261221.md"
OUT = sys.argv[2] if len(sys.argv) > 2 else r"D:\同步文件小新20260627\东泰20260712\0东泰数据库20261220\DSH20261221_市场品种容量与提成汇总.xlsx"
try:
    open(OUT, 'a').close()
except PermissionError:
    OUT = OUT.replace('.xlsx', '_按年.xlsx')
    print("原文件被占用，落盘到:", OUT)

FX = 6.6          # 汇率（出货汇报表口径）
TAX = 1.13        # 退税
KEEP = 0.8        # 每月到手实付80%

MARKETS = ["印尼", "马来", "日本", "缅甸", "柬埔寨", "老挝", "蒙古", "新加坡"]

# 东泰产品目录 45 项（商业化21 + 管线24）
CATALOG = [
    ("双氯芬酸钠", "商业化"), ("双氯芬酸钾", "商业化"), ("双氯芬酸二乙胺", "商业化"),
    ("双氯芬酸", "商业化"), ("双氯芬酸树脂盐", "商业化"), ("双氯芬酸依泊胺", "商业化"),
    ("双氯芬酸β二甲基乙醇胺盐", "商业化"), ("醋氯芬酸", "商业化"), ("盐酸金刚乙胺", "商业化"),
    ("塞来昔布", "商业化"), ("阿西美辛", "商业化"), ("诺氟沙星", "商业化"),
    ("氟芬那酸", "商业化"), ("别嘌醇", "商业化"), ("盐酸萘甲唑啉", "商业化"),
    ("盐酸乙哌立松", "商业化"), ("乌帕替尼", "商业化"), ("奥匹卡朋", "商业化"),
    ("苯酚", "商业化"), ("盐酸利多卡因", "商业化"), ("利多卡因", "商业化"),
    ("达利雷生", "管线"), ("瑞美吉泮", "管线"), ("多西拉敏", "管线"),
    ("比拉斯汀", "管线"), ("吡非尼酮", "管线"), ("伐度司他", "管线"),
    ("盐酸托哌酮", "管线"), ("鲁索替尼", "管线"), ("阿布昔替尼", "管线"),
    ("氘可来昔替尼", "管线"), ("迪高替尼", "管线"), ("盐酸普莫卡因", "管线"),
    ("苯佐卡因", "管线"), ("布比卡因", "管线"), ("阿替卡因", "管线"),
    ("丙胺卡因", "管线"), ("美泊卡因", "管线"), ("哌罗卡因", "管线"),
    ("普鲁卡因", "管线"), ("罗哌卡因", "管线"), ("丁卡因", "管线"),
    ("苏泽曲林", "管线"), ("多替诺雷", "管线"), ("莫奈太尔", "管线"),
]

def rate(product, rmb_kg, cls):
    """提成比例（2027提成比例文件）。tiered 按售价万元/T = RMB/kg/10 分档。
    新产品（管线及文件未设比例者）一律 1%。"""
    T = rmb_kg / 10.0 if rmb_kg else None
    if product == "双氯芬酸钠":
        return 0.005 if T < 7 else (0.01 if T < 15 else 0.02)
    if product == "双氯芬酸钾":
        return 0.005 if T < 7 else (0.01 if T < 20 else 0.02)
    if product == "醋氯芬酸":
        return 0.005 if T < 25 else (0.01 if T < 60 else 0.02)
    if product == "塞来昔布":
        return 0.005 if T < 26.5 else 0.008
    flat = {
        "双氯芬酸二乙胺": 0.01, "双氯芬酸树脂盐": 0.01, "双氯芬酸依泊胺": 0.01,
        "阿西美辛": 0.01, "盐酸金刚乙胺": 0.01, "氟芬那酸": 0.01, "别嘌醇": 0.01,
        "盐酸乙哌立松": 0.01, "利多卡因": 0.01, "盐酸利多卡因": 0.01,
    }
    if product in flat:
        return flat[product]
    return 0.01  # 新产品（管线/文件未设比例）：一律 1%

def num(s):
    """解析数字：纯数值或区间（取中值）；非数字返回 None"""
    s = str(s).strip()
    if s in ('未披露', '', '—'):
        return None
    m = re.match(r'^([\d.]+)\s*[–\-~～至]\s*([\d.]+)$', s)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2
    try:
        return float(s)
    except ValueError:
        return None

def parse_frag(path):
    out = {}  # (market, product) -> dict
    if not os.path.exists(path):
        return out
    market = None
    for line in open(path, encoding='utf-8'):
        s = line.strip()
        m = re.match(r'^##\s*(.+)$', s)
        if m and not s.startswith('|'):
            market = m.group(1).strip()
            continue
        m1 = re.match(r'^#\s*(\S+?)\s*提取片段', s)
        if m1 and market is None:
            market = m1.group(1)
            continue
        if s.startswith('|') and market and '---' not in s:
            cells = [c.strip() for c in s.strip('|').split('|')]
            if len(cells) >= 5 and cells[0] not in ('品种', '市场'):
                out[(market, cells[0])] = {
                    'qty': num(cells[1]), 'qty_src': cells[2],
                    'usd': num(cells[3]), 'usd_src': cells[4],
                }
    return out

frag = parse_frag(DRAFT)
print("中转稿解析:", len(frag), "行")

# ---- SQL 报价记录聚合（库内均价，优先级最高）----
DB_QUOTES = {
    ("印尼", "双氯芬酸钠"): (13.93, "SQL报价记录80笔均价"), ("印尼", "双氯芬酸钾"): (23.76, "SQL报价记录54笔均价"),
    ("印尼", "别嘌醇"): (34.40, "SQL报价记录39笔均价"), ("印尼", "塞来昔布"): (96.93, "SQL报价记录46笔均价"),
    ("印尼", "盐酸乙哌立松"): (76.93, "SQL报价记录15笔均价"), ("印尼", "利多卡因"): (59.00, "SQL报价记录2笔均价"),
    ("印尼", "盐酸萘甲唑啉"): (725.00, "SQL报价记录2笔均价"), ("印尼", "苯酚"): (187.62, "SQL报价记录8笔均价"),
    ("印尼", "双氯芬酸二乙胺"): (29.55, "SQL报价记录11笔均价"),
    ("马来", "双氯芬酸钠"): (24.26, "SQL报价记录47笔均价"), ("马来", "别嘌醇"): (36.00, "SQL报价记录3笔均价"),
    ("马来", "塞来昔布"): (63.67, "SQL报价记录3笔均价"), ("马来", "盐酸乙哌立松"): (190.00, "SQL报价记录2笔均价"),
    ("马来", "盐酸萘甲唑啉"): (796.67, "SQL报价记录3笔均价"), ("马来", "双氯芬酸二乙胺"): (54.50, "SQL报价记录8笔均价"),
    ("马来", "双氯芬酸"): (63.50, "SQL报价记录2笔均价"),
    ("日本", "双氯芬酸钠"): (45.64, "SQL报价记录9笔均价"), ("日本", "塞来昔布"): (42.85, "SQL报价记录5笔均价"),
    ("日本", "盐酸乙哌立松"): (60.00, "SQL报价记录2笔均价"), ("日本", "苯酚"): (135.00, "SQL报价记录3笔均价"),
    ("日本", "别嘌醇"): (46.00, "SQL出货汇报_市场项目预计提成（USD价格）"),
    ("缅甸", "双氯芬酸钠"): (10.89, "SQL报价记录16笔均价"), ("缅甸", "别嘌醇"): (31.19, "SQL报价记录8笔均价"),
    ("柬埔寨", "双氯芬酸钠"): (8.08, "SQL报价记录9笔均价"), ("柬埔寨", "盐酸乙哌立松"): (73.43, "SQL报价记录3笔均价"),
    ("新加坡", "别嘌醇"): (37.75, "SQL报价记录4笔均价"),
    ("老挝", "双氯芬酸钠"): (9.5, "SQL报价记录1笔均价"),
}

# ---- SQL 出货汇报表市场容量（日本三行）----
JP_CAP = {("日本", "塞来昔布"): 16000, ("日本", "别嘌醇"): 20000, ("日本", "双氯芬酸钠"): 10000}

def get(market, product):
    """返回 (qty, qty_src, usd, usd_src) —— 容量优先级：中转稿（IMS/海关实测）；
    均价优先级：SQL报价记录 > 中转稿"""
    keys = [product]
    if product == "双氯芬酸钠":
        keys.append("双氯芬酸钠/钾")
    f = None
    for k in keys:
        f = frag.get((market, k))
        if f:
            break
    dq = DB_QUOTES.get((market, product))
    qty = qty_src = usd = usd_src = None
    if f:
        qty, qty_src = f['qty'], f['qty_src']
        usd, usd_src = f['usd'], f['usd_src']
    if (market, product) in JP_CAP and qty is None:
        qty, qty_src = JP_CAP[(market, product)], "SQL出货汇报_市场项目预计提成（市场容量）"
    if dq:
        usd, usd_src = dq
    return qty, qty_src, usd, usd_src

# ---- 生成 ----
wb = Workbook()
ws = wb.active
ws.title = "汇总"

headers = ["市场", "品种", "目录分类", "市场年需求量(kg)", "需求量推算说明",
           "市场API均价(RMB/kg)", "市场API均价(USD/kg)", "均价来源说明", "市场年API采购人民币总额(元)",
           "提成比例", "预期年提成(元/年到手)", "提成计算说明"]
ws.append(headers)

thin = Border(*[Side(style='thin', color='D9D9D9')]*4)
hfill = PatternFill('solid', fgColor='1F4E78')
hfont = Font(color='FFFFFF', bold=True)
miss_fill = PatternFill('solid', fgColor='FFF2CC')

for c in ws[1]:
    c.fill, c.font = hfill, hfont
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = thin

acc = {mk: [0, 0.0, 0.0] for mk in MARKETS}

for market in MARKETS:
    for product, cls in CATALOG:
        qty, qty_src, usd, usd_src = get(market, product)
        rmb = round(usd * FX, 2) if usd is not None else None
        total = round(qty * rmb, 2) if (qty and rmb) else None
        comm = round(total * TAX * rate(product, rmb, cls) * KEEP, 2) if (qty and rmb) else None
        ws.append([market, product, cls,
                   qty if qty is not None else "未披露",
                   qty_src or "",
                   None,   # F列 RMB/kg =G×6.6 公式
                   usd if usd is not None else "未披露",
                   usd_src or "",
                   None,   # I列 采购总额 =D×F 公式
                   None,   # J列 提成比例
                   None,   # K列 年提成 公式
                   "采购额×1.13退税×提成比例×0.8（美金口径；改USD全链联动）"])
        row = ws.max_row
        if usd is not None:
            ws.cell(row=row, column=6).value = f"=G{row}*{FX}"
            if qty is not None:
                ws.cell(row=row, column=9).value = f"=D{row}*F{row}"
                if product == "双氯芬酸钠":
                    ws.cell(row=row, column=10).value = f"=IF(F{row}<70,0.5%,IF(F{row}<150,1%,2%))"
                    ws.cell(row=row, column=11).value = f"=I{row}*1.13*IF(F{row}<70,0.5%,IF(F{row}<150,1%,2%))*0.8"
                elif product == "双氯芬酸钾":
                    ws.cell(row=row, column=10).value = f"=IF(F{row}<70,0.5%,IF(F{row}<200,1%,2%))"
                    ws.cell(row=row, column=11).value = f"=I{row}*1.13*IF(F{row}<70,0.5%,IF(F{row}<200,1%,2%))*0.8"
                elif product == "醋氯芬酸":
                    ws.cell(row=row, column=10).value = f"=IF(F{row}<250,0.5%,IF(F{row}<600,1%,2%))"
                    ws.cell(row=row, column=11).value = f"=I{row}*1.13*IF(F{row}<250,0.5%,IF(F{row}<600,1%,2%))*0.8"
                elif product == "塞来昔布":
                    ws.cell(row=row, column=10).value = f"=IF(F{row}<265,0.5%,0.8%)"
                    ws.cell(row=row, column=11).value = f"=I{row}*1.13*IF(F{row}<265,0.5%,0.8%)*0.8"
                else:
                    r = rate(product, rmb, cls)
                    ws.cell(row=row, column=10).value = f"{r*100:.2f}%"
                    ws.cell(row=row, column=11).value = f"=I{row}*1.13*{r}*0.8"
                acc[market][0] += 1
                acc[market][1] += total or 0
                acc[market][2] += comm or 0
        for c in ws[row]:
            c.border = thin
            c.alignment = Alignment(vertical='center', wrap_text=True)
        if qty is None or usd is None:
            for col in (4, 6, 7):
                ws.cell(row=row, column=col).fill = miss_fill

widths = [8, 16, 8, 14, 30, 14, 14, 26, 18, 9, 14, 30]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:L{ws.max_row}"

# ---- 市场年汇总表 ----
s3 = wb.create_sheet("市场年汇总")
s3.append(["市场", "有数品种数", "市场年API采购总额(元)", "预期年提成合计(元/年到手)"])
for c in s3[1]:
    c.fill, c.font = hfill, hfont
    c.alignment = Alignment(horizontal='center', vertical='center')
    c.border = thin

for market in MARKETS:
    a = acc.get(market, [0, 0.0, 0.0])
    s3.append([market, a[0], round(a[1], 2), round(a[2], 2)])
s3.append(["合计", sum(a[0] for a in acc.values()),
           round(sum(a[1] for a in acc.values()), 2), round(sum(a[2] for a in acc.values()), 2)])
for row in s3.iter_rows(min_row=2):
    for c in row:
        c.border = thin
        c.alignment = Alignment(horizontal='center')
for col, w in zip("ABCD", (10, 12, 22, 24)):
    s3.column_dimensions[col].width = w

# ---- 说明表 ----
s2 = wb.create_sheet("说明与数据源")
notes = [
    ("市场-品种容量与提成汇总（DSH）", ""),
    ("", ""),
    ("一、模板结构", ""),
    ("行：8 市场 × 45 品种（东泰产品目录全部）＝ 360 行", ""),
    ("列1 市场｜列2 品种｜列3 目录分类｜列4 市场年需求量(kg，数值)｜列5 需求量推算说明", ""),
    ("列6 市场API均价(RMB/kg)＝列7×6.6 公式｜列7 市场API均价(USD/kg)＝手动调价输入列｜列8 均价来源说明", ""),
    ("列9 采购总额＝列4×列6 公式｜列10 提成比例｜列11 预期年提成(元/年到手)＝列9×1.13×列10×0.8 公式｜列12 说明", ""),
    ("联动关系：手动改列7 USD → 列6 RMB → 列9 采购额 → 列11 年提成 自动重算；分级品种列10比例也随价联动", ""),
    ("", ""),
    ("二、提成计算方式（东泰口径）", ""),
    ("美金来款：美金×汇率×1.13退税×提成比例×0.8（每月到手实付80%）", ""),
    ("人民币来款：来款额×提成比例×0.8", ""),
    ("本表口径：市场 API 采购按美金 FOB 计，汇率 6.6（与出货汇报_市场项目预计提成表一致）", ""),
    ("预期年提成 = 市场年采购总额(RMB) × 1.13 × 提成比例 × 0.8（年口径，每月到手实付 80%）", ""),
    ("「市场年汇总」表按市场加总：有数品种数 / 年采购总额 / 预期年提成合计", ""),
    ("提成比例：2027提成比例20261218.md；双氯芬酸钠/钾、醋氯芬酸、塞来昔布按售价万元/T 分档（公式随USD联动）", ""),
    ("分档换算：售价万元/T = 均价RMB/kg ÷ 10（双氯芬酸钠 <70 →0.5%，70-150 →1%，≥150 →2%）", ""),
    ("2026-12-21 用户裁定：新产品（管线品种及2027文件未设比例者）提成一律按 1% 计算", ""),
    ("", ""),
    ("三、数据来源（按优先级）", ""),
    ("需求量推算：1. IMS 终端用量（主依据）｜2. 海关数据（Obsidian 库 22E_海关数据areas，辅）｜3. OB 库客户年需求量推定表（22F）｜4. 发货数量仅参考不作容量依据", ""),
    ("1. SQL 东泰数据库报价记录（报价成本_Leo报价_订单汇总，均价）", ""),
    ("2. OB 资料库 市场-品种梳理文件（IMS/海关/BPOM/PMDA 口径）", ""),
    ("3. 出货汇报_市场项目预计提成（日本容量：塞来16000kg/别嘌醇20000kg/钠10000kg）", ""),
    ("4. 海关数据文件（22E_海关数据areas：缅/柬/马/印尼，印度出口+进口口径，累计年化）", ""),
    ("5. 22F 印尼项目 客户年需求量推定表（海关2023-2026＋IMS2023 按品种汇总）", ""),
    ("6. 五国API需求量与价格推算表（2026-12-21 用户裁定：推算口径非实测，不采信，相关格一律未披露）", ""),
    ("7. SQL 报价记录订单量推算——2026-12-23 用户裁定：订单量仅反映东泰自身销量，不作为市场容量依据（均价列保留）", ""),
    ("", ""),
    ("四、数据完备度（诚实披露）", ""),
    ("容量有数格子：IMS 实测（印尼/马来/日本）+ 海关数据年化（缅甸/柬埔寨/马来补缺）；老挝/蒙古/新加坡无 IMS 无海关，仍未披露", ""),
    ("SQL 报价记录的订单量仅反映东泰自身销量，2026-12-23 起不作为市场容量依据（该裁定覆盖此前按订单量推算填入的格子）", ""),
    ("缅甸/柬埔寨双氯芬酸钠/别嘌醇仅有 SQL 报价均价（实测），无量故无采购额；编数为零，全部数字可溯源", ""),
    ("未披露单元格为黄色底纹；编数为零，全部数字可溯源到上述来源", ""),
    ("检索时点：（生成时填写，Asia/Shanghai）", ""),
]
for r in notes:
    s2.append(list(r))
s2.column_dimensions['A'].width = 110
s2['A1'].font = Font(bold=True, size=13)

wb.save(OUT)
print("SAVED", OUT)
print("rows:", ws.max_row - 1)
