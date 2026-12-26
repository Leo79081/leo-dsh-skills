#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dt-quote-ledger: read / append rows in Leo's quote ledger (Leo报价&订单汇总).

Usage:
  python ledger.py info
  python ledger.py list --terminal IFARS --product 双氯芬酸钾 [--last 20]
  python ledger.py tonnage [--product 双氯芬酸钾]
  python ledger.py append --file payload.json [--dry-run]

Notes:
  - Reads/writes the xlsx at the XML level (zipfile) on purpose: sheet-agent writes are
    silently dropped for rows 3-408 and openpyxl breaks x14 conditional formats.
  - Never edits rows other than the newly appended one.
  - Refuses to write while WPS/Excel holds the file open (asks the user to close it first).
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

LEDGER = r"D:\同步文件小新20260627\东泰 桌面20260712\A 报价成本计算 回款 侯梦园20260522.xlsx"
SHEET = "xl/worksheets/sheet1.xml"
SST = "xl/sharedStrings.xml"
EPOCH = dt.date(1899, 12, 30)

STYLES = {
    "A": 246, "B": 247, "C": 247, "D": 248, "E": 249, "F": 248, "G": 250, "H": 251,
    "I": 252, "J": 253, "K": 254, "L": 255, "M": 256, "N": 257, "O": 257, "P": 258,
    "Q": 259, "R": 259, "S": 260, "T": 261, "U": 262, "V": 263, "W": 264, "X": 265,
    "Y": 266, "Z": 266, "AA": 239, "AB": 84,
}

CELL_RE = re.compile(r'<c r="([A-Z]+)(\d+)"([^>]*?)(?:/>|>(.*?)</c>)', re.S)
ROW_RE = re.compile(r'<row r="(\d+)"[^>]*?(?:/>|>(.*?)</row>)', re.S)
SI_RE = re.compile(r"<si>(.*?)</si>", re.S)
TXT_RE = re.compile(r"<t(?:\s[^>]*)?>(.*?)</t>", re.S)


def fmt_num(v):
    """Excel-friendly plain number representation."""
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, int):
        return str(v)
    f = float(v)
    if abs(f - round(f)) < 1e-9:
        return str(int(round(f)))
    return repr(round(f, 12))


def serial_to_date(n):
    try:
        return (EPOCH + dt.timedelta(days=int(float(n)))).isoformat()
    except Exception:
        return ""


def date_to_serial(s):
    if re.fullmatch(r"\d{5}", str(s)):
        return int(s)
    d = dt.date.fromisoformat(str(s)[:10])
    return (d - EPOCH).days


def load(path):
    z = zipfile.ZipFile(path)
    sheet = z.read(SHEET).decode("utf-8")
    sst = z.read(SST).decode("utf-8")
    z.close()
    items = SI_RE.findall(sst)
    ss = []
    for it in items:
        parts = TXT_RE.findall(it)
        ss.append("".join(parts) if parts else "")
    return sheet, sst, ss


def parse_rows(sheet, ss):
    rows = {}
    for m in ROW_RE.finditer(sheet):
        rn = int(m.group(1))
        body = m.group(2) or ""
        cells = {}
        for cm in CELL_RE.finditer(body):
            col, attrs, inner = cm.group(1), cm.group(3) or "", cm.group(4) or ""
            v = re.search(r"<v>(.*?)</v>", inner, re.S)
            v = v.group(1) if v else ""
            if 't="s"' in attrs and v != "":
                try:
                    v = ss[int(v)]
                except Exception:
                    pass
            f = re.search(r"<f[^>]*>(.*?)</f>", inner, re.S)
            cells[col] = {"v": v, "f": f.group(1) if f else ""}
        rows[rn] = cells
    return rows


def tonnage_table(rows):
    """AC:AG table; first occurrence inside rows 6..62 wins (same as VLOOKUP)."""
    table = {}
    for rn in range(6, 63):
        c = rows.get(rn, {})
        name = c.get("AC", {}).get("v", "").strip()
        if not name or name in table:
            continue
        try:
            price = float(c.get("AF", {}).get("v", ""))
        except Exception:
            continue
        table[name] = (price, rn)
    return table


def check_writable(path):
    try:
        f = open(path, "r+b")
        f.close()
        return True, ""
    except OSError as e:
        return False, str(e)


def backup_path(path):
    base, ext = os.path.splitext(path)
    stamp = dt.date.today().strftime("%Y%m%d")
    cand = "%s.写入前%s%s" % (base, stamp, ext)
    i = 2
    while os.path.exists(cand):
        cand = "%s.写入前%s-%d%s" % (base, stamp, i, ext)
        i += 1
    return cand


# ----------------------------------------------------------------------------- commands

def cmd_info(args):
    path = args.file
    if not os.path.exists(path):
        print("MISSING", path)
        return 2
    sheet, sst, ss = load(path)
    rows = parse_rows(sheet, ss)
    data = [r for r in rows if r >= 3]
    last = max(data) if data else 2
    dim = re.search(r'<dimension ref="([^"]+)"', sheet)
    af = re.search(r'<autoFilter ref="([^"]+)"', sheet)
    so = re.search(r'<sortState ref="([^"]+)"', sheet)
    hidden = len(re.findall(r'<row r="\d+"[^>]*hidden="1"', sheet))
    ok, why = check_writable(path)
    print("file       :", path)
    print("size/mtime :", os.path.getsize(path), dt.datetime.fromtimestamp(os.path.getmtime(path)))
    print("last row   :", last, "(next append -> %d)" % (last + 1))
    print("dimension  :", dim.group(1) if dim else "-")
    print("autoFilter :", af.group(1) if af else "-")
    print("sortState  :", so.group(1) if so else "-")
    print("hidden rows:", hidden, "| filter active:", "yes" if hidden else "no")
    print("writable   :", ok, "" if ok else "(file open in WPS/Excel? close it first)")
    return 0


def cmd_list(args):
    sheet, sst, ss = load(args.file)
    rows = parse_rows(sheet, ss)
    hits = []
    for rn in sorted(rows):
        if rn < 3:
            continue
        c = rows[rn]
        g = lambda k: c.get(k, {}).get("v", "").strip()
        if args.terminal and args.terminal.lower() not in g("E").lower():
            continue
        if args.product and args.product not in g("D"):
            continue
        if args.country and args.country not in g("C"):
            continue
        hits.append(rn)
    if not hits:
        print("no match")
        return 0
    shown = hits[-args.last:]
    print("filters: terminal=%r product=%r -> %d rows (showing last %d)" % (args.terminal, args.product, len(hits), len(shown)))
    hdr = ["row", "date", "country", "product", "terminal", "agent", "terms", "qty", "price", "fx", "P", "K", "T", "M"]
    print(" | ".join(hdr))
    for rn in shown:
        c = rows[rn]
        g = lambda k: c.get(k, {}).get("v", "").strip()
        print(" | ".join([
            str(rn), serial_to_date(g("B")) or g("B"), g("C"), g("D"), g("E"), g("F"), g("G"),
            g("H"), g("I"), g("J"), g("P"), g("K"), g("T"), g("M"),
        ]))
    return 0


def cmd_tonnage(args):
    sheet, sst, ss = load(args.file)
    rows = parse_rows(sheet, ss)
    table = tonnage_table(rows)
    if args.product:
        if args.product in table:
            p, rn = table[args.product]
            print("%s -> %s CNY/kg (row %d)" % (args.product, fmt_num(p), rn))
            return 0
        print("NOT FOUND in AC:AG table:", args.product)
        print("available:", ", ".join(sorted(table)))
        return 1
    for k, (p, rn) in table.items():
        print("%-16s %s CNY/kg (row %d)" % (k, fmt_num(p), rn))
    return 0


def cmd_append(args):
    path = args.file
    with open(args.payload, "r", encoding="utf-8-sig") as fh:
        p = json.load(fh)

    missing = [k for k in ("date", "country", "product", "terminal", "agent", "terms", "qty", "price", "fx")
               if p.get(k) in (None, "")]
    if missing:
        print("payload missing:", missing)
        return 2

    price = float(p["price"]); qty = float(p["qty"]); fx = float(p["fx"])
    w = float(p.get("w", 0.01)); x = float(p.get("x", 1))
    freight = p.get("freight", None)
    has_p = freight not in (None, "", 0) and float(freight) != 0
    P = float(freight) if has_p else 0.0

    sheet, sst, ss = load(path)
    ET.fromstring(sheet.encode("utf-8"))
    ET.fromstring(sst.encode("utf-8"))
    rows = parse_rows(sheet, ss)

    table = tonnage_table(rows)
    if p["product"] not in table:
        print("UNKNOWN product (must match AC column exactly):", p["product"])
        print("available:", ", ".join(sorted(table)))
        return 2
    m_price, m_row = table[p["product"]]

    last_row = max(r for r in rows if r >= 3)
    n = last_row + 1

    if "hidden" in p and p["hidden"] is not None:
        hidden = bool(p["hidden"])
    else:
        hidden = bool(re.search(r'<row r="\d+"[^>]*hidden="1"', sheet))

    # ---- shared strings: reuse existing, append new
    new_ss = []          # texts appended
    new_items = []       # <si> xml appended
    idx = {}

    def intern(val):
        s = str(val)
        for i, t in enumerate(ss):
            if t == s:
                return i
        for j, t in enumerate(new_ss):
            if t == s:
                return len(ss) + j
        new_ss.append(s)
        attr = ' xml:space="preserve"' if s != s.strip() else ""
        new_items.append("<si><t%s>%s</t></si>" % (attr, escape(s)))
        return len(ss) + len(new_ss) - 1

    s_cols = []
    for col, key in (("A", "remark"), ("C", "country"), ("D", "product"), ("E", "terminal"), ("F", "agent"), ("G", "terms")):
        val = p.get(key, "")
        if col == "A" and (val is None or str(val) == ""):
            continue
        idx[col] = intern(val)
        s_cols.append(col)
    s_count_add = len(s_cols)
    ss_all = ss + new_ss

    serial = date_to_serial(p["date"])

    K = price * fx
    L = K * 1.13
    M = m_price
    N = price * qty
    O = K * qty
    Q = P / fx if has_p else 0.0
    R = Q / qty if has_p else 0.0
    T = K * qty * 1.13 - P
    U = T / qty
    V = U / fx
    Y = w * T * x * 0.8
    Z = price * qty - Q

    cells = []
    if "A" in idx:
        cells.append('<c r="A%d" s="%d" t="s"><v>%d</v></c>' % (n, STYLES["A"], idx["A"]))
    else:
        cells.append('<c r="A%d" s="%d"/>' % (n, STYLES["A"]))
    cells.append('<c r="B%d" s="%d"><v>%d</v></c>' % (n, STYLES["B"], serial))
    for col in ("C", "D", "E", "F", "G"):
        cells.append('<c r="%s%d" s="%d" t="s"><v>%d</v></c>' % (col, n, STYLES[col], idx[col]))
    cells.append('<c r="H%d" s="%d"><v>%s</v></c>' % (n, STYLES["H"], fmt_num(qty)))
    cells.append('<c r="I%d" s="%d"><v>%s</v></c>' % (n, STYLES["I"], fmt_num(price)))
    cells.append('<c r="J%d" s="%d"><v>%s</v></c>' % (n, STYLES["J"], fmt_num(fx)))
    cells.append('<c r="K%d" s="%d"><f>I%d*J%d</f><v>%s</v></c>' % (n, STYLES["K"], n, n, fmt_num(K)))
    cells.append('<c r="L%d" s="%d"><f>K%d*1.13</f><v>%s</v></c>' % (n, STYLES["L"], n, fmt_num(L)))
    cells.append('<c r="M%d" s="%d"><f>VLOOKUP(D%d,$AC$6:$AG$62,4,FALSE)</f><v>%s</v></c>' % (n, STYLES["M"], n, fmt_num(M)))
    cells.append('<c r="N%d" s="%d"><f>I%d*H%d</f><v>%s</v></c>' % (n, STYLES["N"], n, n, fmt_num(N)))
    cells.append('<c r="O%d" s="%d"><f>K%d*H%d</f><v>%s</v></c>' % (n, STYLES["O"], n, n, fmt_num(O)))
    if has_p:
        cells.append('<c r="P%d" s="%d"><v>%s</v></c>' % (n, STYLES["P"], fmt_num(P)))
        cells.append('<c r="Q%d" s="%d"><f>P%d/J%d</f><v>%s</v></c>' % (n, STYLES["Q"], n, n, fmt_num(Q)))
        cells.append('<c r="R%d" s="%d"><f>Q%d/H%d</f><v>%s</v></c>' % (n, STYLES["R"], n, n, fmt_num(R)))
    else:
        cells.append('<c r="P%d" s="%d"/>' % (n, STYLES["P"]))
        cells.append('<c r="Q%d" s="%d"/>' % (n, STYLES["Q"]))
        cells.append('<c r="R%d" s="%d"/>' % (n, STYLES["R"]))
    cells.append('<c r="S%d" s="%d"/>' % (n, STYLES["S"]))
    cells.append('<c r="T%d" s="%d"><f>K%d*H%d*1.13-P%d</f><v>%s</v></c>' % (n, STYLES["T"], n, n, n, fmt_num(T)))
    cells.append('<c r="U%d" s="%d"><f>T%d/H%d</f><v>%s</v></c>' % (n, STYLES["U"], n, n, fmt_num(U)))
    cells.append('<c r="V%d" s="%d"><f>U%d/J%d</f><v>%s</v></c>' % (n, STYLES["V"], n, n, fmt_num(V)))
    cells.append('<c r="W%d" s="%d"><v>%s</v></c>' % (n, STYLES["W"], fmt_num(w)))
    cells.append('<c r="X%d" s="%d"><v>%s</v></c>' % (n, STYLES["X"], fmt_num(x)))
    cells.append('<c r="Y%d" s="%d"><f>W%d*T%d*X%d*0.8</f><v>%s</v></c>' % (n, STYLES["Y"], n, n, n, fmt_num(Y)))
    cells.append('<c r="Z%d" s="%d"><f>I%d*H%d-Q%d</f><v>%s</v></c>' % (n, STYLES["Z"], n, n, n, fmt_num(Z)))
    cells.append('<c r="AA%d" s="%d"/>' % (n, STYLES["AA"]))
    cells.append('<c r="AB%d" s="%d"/>' % (n, STYLES["AB"]))

    row_attr = 'r="%d" s="41" customFormat="1"%s customHeight="1" spans="1:33"' % (n, ' hidden="1"' if hidden else "")
    new_row = "<row %s>%s</row>" % (row_attr, "".join(cells))

    sheet2 = sheet.replace("</sheetData>", new_row + "</sheetData>", 1)
    if sheet2 == sheet:
        print("INTERNAL: </sheetData> not found")
        return 5

    m = re.search(r'<dimension ref="([A-Z]+)(\d+):([A-Z]+)(\d+)"/>', sheet2)
    if m:
        sheet2 = (sheet2[:m.start()]
                  + '<dimension ref="%s%s:%s%d"/>' % (m.group(1), m.group(2), m.group(3), max(int(m.group(4)), n))
                  + sheet2[m.end():])
    for tag in ("autoFilter", "sortState"):
        pat = re.compile(r'(<%s\b[^>]*?\bref=")([A-Z]+)(\d+):([A-Z]+)(\d+)(")' % tag)
        mm = pat.search(sheet2)
        if mm:
            rep = "%s%s%s:%s%d%s" % (mm.group(1), mm.group(2), mm.group(3), mm.group(4), max(int(mm.group(5)), n), mm.group(6))
            sheet2 = sheet2[:mm.start()] + rep + sheet2[mm.end():]

    sst2 = sst
    if new_items:
        ms = re.search(r"<sst\b[^>]*>", sst2)
        head = ms.group(0)
        new_head = head
        c_count = re.search(r'\bcount="(\d+)"', head)
        c_uniq = re.search(r'\buniqueCount="(\d+)"', head)
        if c_count:
            new_head = new_head.replace(c_count.group(0), 'count="%d"' % (int(c_count.group(1)) + s_count_add))
        if c_uniq:
            new_head = new_head.replace(c_uniq.group(0), 'uniqueCount="%d"' % (int(c_uniq.group(1)) + len(new_items)))
        sst2 = sst2.replace(head, new_head, 1)
        sst2 = sst2.replace("</sst>", "".join(new_items) + "</sst>", 1)

    summary = {
        "row": n, "hidden": hidden, "date": p["date"], "serial": serial,
        "country": p["country"], "product": p["product"], "terminal": p["terminal"],
        "agent": p["agent"], "terms": p["terms"], "qty": qty, "price": price, "fx": fx,
        "K": K, "L": L, "M": M, "N": N, "O": O,
        "P": P if has_p else None, "Q": Q if has_p else None, "R": R if has_p else None,
        "T": T, "U": U, "V": V, "Y": Y, "Z": Z,
        "new_shared_strings": len(new_items),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))

    if args.dry_run:
        print("[dry-run] not written")
        return 0

    ok, why = check_writable(path)
    if not ok:
        print("WRITE BLOCKED:", why)
        print("Close the workbook in WPS/Excel, then rerun.")
        return 3

    # ---- validate in memory before touching disk
    try:
        ET.fromstring(sheet2.encode("utf-8"))
        ET.fromstring(sst2.encode("utf-8"))
    except ET.ParseError as e:
        print("XML parse error:", e)
        return 4
    rows2 = parse_rows(sheet2, ss_all)
    for rn, c in rows.items():
        if rn not in rows2 or rows2[rn] != c:
            print("INTERNAL: old row changed:", rn)
            return 5
    if sheet2.count('t="e"') > sheet.count('t="e"'):
        print("INTERNAL: error cells increased")
        return 5

    bak = backup_path(path)
    shutil.copy2(path, bak)
    print("backup:", bak)

    fd, tmp = tempfile.mkstemp(suffix=".xlsx", dir=os.path.dirname(path))
    os.close(fd)
    try:
        zin = zipfile.ZipFile(path)
        zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == SHEET:
                data = sheet2.encode("utf-8")
            elif item.filename == SST:
                data = sst2.encode("utf-8")
            zout.writestr(item, data)
        zout.close()
        zin.close()
        z = zipfile.ZipFile(tmp)
        bad = z.testzip()
        z.close()
        if bad is not None:
            print("zip check failed:", bad)
            return 6
        os.replace(tmp, path)
    except PermissionError as e:
        print("WRITE BLOCKED:", e)
        try:
            os.remove(tmp)
        except Exception:
            pass
        return 3
    print("written:", path)
    print("verify with: ledger.py info / ledger.py list --terminal ...")
    return 0


def main():
    ap = argparse.ArgumentParser(description="DT quote ledger XML reader/writer")
    ap.add_argument("--file", default=LEDGER, help="override xlsx path (default: Leo's ledger)")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True

    s = sub.add_parser("info"); s.set_defaults(func=cmd_info)
    s = sub.add_parser("list")
    s.add_argument("--terminal", default="")
    s.add_argument("--product", default="")
    s.add_argument("--country", default="")
    s.add_argument("--last", type=int, default=25)
    s.set_defaults(func=cmd_list)
    s = sub.add_parser("tonnage"); s.add_argument("--product", default=""); s.set_defaults(func=cmd_tonnage)
    s = sub.add_parser("append")
    s.add_argument("--payload", required=True)
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_append)

    args = ap.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
