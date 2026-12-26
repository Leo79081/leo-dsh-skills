#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""东泰数据库技能配套：Excel 源文件增删信息（安全可重跑）。

配套技能 leo-dt-db-20261220。铁律顺序：改 xlsx → db.py rebuild → 验证。
本脚本只动单元格/行，不碰公式以外的结构；动真文件前先 --dry-run。

用法：
  py xlsx_edit.py set --file "文件.xlsx" --sheet "工作表" --append "品名=X,数量=100"
  py xlsx_edit.py set --file "文件.xlsx" --sheet "工作表" --where "品名=X" --set "单价=34"
  py xlsx_edit.py clear --file "文件.xlsx" --sheet "工作表" --where "品名=X" --clear "备注"
  py xlsx_edit.py clear --file "文件.xlsx" --sheet "工作表" --where "品名=X" --delete
  通用参数：--dry-run（只看计划不落盘）、--force-formula（明知该表有公式仍要改）
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # 0东泰数据库20261220
BACKUP_DIR = ROOT / "检索工具" / "_backup_xlsx"

_WS = re.compile(r"\s+")


def norm(v) -> str:
    if v is None:
        return ""
    if isinstance(v, str):
        return _WS.sub(" ", v).strip()
    return str(v)


def is_empty(v) -> bool:
    return norm(v) == ""


def parse_kv(s: str):
    """'列=值' -> (列, 值)；值里的逗号由调用方用引号保护，这里按首个 = 切。"""
    i = s.find("=")
    if i <= 0:
        raise SystemExit("bad pair (需要 列=值): %r" % s)
    return s[:i].strip(), s[i + 1:]


def split_pairs(s: str):
    """按逗号切分；带引号包裹的整段（含逗号）算一个。"""
    out, buf, inq = [], "", False
    for ch in s:
        if ch == '"':
            inq = not inq
            continue
        if ch == "," and not inq:
            if buf.strip():
                out.append(buf.strip())
            buf = ""
            continue
        buf += ch
    if buf.strip():
        out.append(buf.strip())
    return out


def parse_pairs(s: str):
    """'列=值,列=值' -> [(列, 值), ...]"""
    return [parse_kv(p) for p in split_pairs(s)]


def to_val(s: str):
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s


def detect_header(rows):
    """与 db.py 相同的表头识别（第一行全是短文本标签、下面有数据）。"""
    _RE_NUM = re.compile(r"^[+-]?\d[\d,\s]*(\.\d+)?%?$")
    _RE_DATE = re.compile(r"^\d{1,4}[-/.年]\d{1,2}([-/.月]\d{1,2}日?)?$")

    def is_label(v):
        if not isinstance(v, str):
            return False
        s = v.strip()
        if not s or _RE_NUM.match(s) or _RE_DATE.match(s):
            return False
        return True

    if not rows:
        return None
    head = rows[:12]
    counts = [sum(1 for c in r if not is_empty(c)) for r in head]
    maxc = max(counts) if counts else 0
    if maxc < 3:
        return None
    best_i, best_score = None, -1e9
    for i, r in enumerate(head):
        ne = [c for c in r if not is_empty(c)]
        k = len(ne)
        if k < 3 or not all(is_label(c) for c in ne):
            continue
        if sum(len(str(c).strip()) for c in ne) / k > 24:
            continue
        if k < max(3, 0.45 * maxc):
            continue
        nxt = counts[i + 1: i + 6]
        if not nxt or max(nxt) < max(2, 0.5 * k):
            continue
        score = k - i * 0.2
        if score > best_score:
            best_i, best_score = i, score
    return best_i


def main(argv=None):
    ap = argparse.ArgumentParser(prog="xlsx_edit.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("set", "clear"):
        p = sub.add_parser(name)
        p.add_argument("--file", required=True)
        p.add_argument("--sheet", required=True)
        p.add_argument("--where", help="筛选：列=值，逗号分隔多组")
        p.add_argument("--set", help="改值：列=值，逗号分隔")
        p.add_argument("--append", help="追加整行：列=值，逗号分隔")
        p.add_argument("--clear", help="清空列：列名，逗号分隔")
        p.add_argument("--delete", action="store_true", help="删除整行")
        p.add_argument("--dry-run", action="store_true")
        p.add_argument("--force-formula", action="store_true")
        p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    from openpyxl import load_workbook

    fpath = Path(args.file)
    if not fpath.is_absolute():
        fpath = ROOT / fpath
    if not fpath.exists():
        print(json.dumps({"error": "文件不存在: %s" % fpath}, ensure_ascii=False))
        return 1

    wb = load_workbook(fpath, data_only=False)
    if args.sheet not in wb.sheetnames:
        print(json.dumps({"error": "工作表不存在: %s（现有: %s）" % (args.sheet, ", ".join(wb.sheetnames))}, ensure_ascii=False))
        return 1
    ws = wb[args.sheet]

    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    hidx = detect_header(rows)
    if hidx is None:
        print(json.dumps({"error": "该表识别不到表头（说明页/表单式），本工具只支持规整表。改用 SQL 或手工处理。"}, ensure_ascii=False))
        return 1
    header = [norm(c) for c in rows[hidx]]
    colmap = {}
    for i, name in enumerate(header):
        if name and name not in colmap:
            colmap[name] = i

    plan = {"file": fpath.name, "sheet": args.sheet, "header_row": hidx + 1, "ops": []}

    # 公式护栏：该表有公式时 openpyxl 保存会丢缓存值，rebuild 会读不到数
    n_formula = sum(1 for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
    if n_formula and not args.force_formula:
        msg = ("该表有 %d 个公式单元格。openpyxl 保存会丢掉公式缓存值，"
               "rebuild 后这些列在库里会变空/变文本。改这类表建议在 Excel 里改；"
               "确要用本脚本加 --force-formula。" % n_formula)
        print(json.dumps({"error": msg, "n_formula": n_formula}, ensure_ascii=False))
        return 2

    def need_cols(names, tag):
        missing = [n for n in names if n not in colmap]
        if missing:
            print(json.dumps({"error": "%s 找不到列: %s（现有列: %s）" % (tag, missing, list(colmap)[:15])}, ensure_ascii=False))
            return False
        return True

    where = parse_pairs(args.where) if args.where else []
    sets = parse_pairs(args.set) if args.set else []
    clears = [c.strip() for c in split_pairs(args.clear or "") if c.strip()]
    appends = parse_pairs(args.append) if args.append else []

    if args.cmd == "set":
        if appends:
            if not need_cols([k for k, _ in appends], "append"):
                return 1
        if sets:
            if not need_cols([k for k, _ in sets], "set"):
                return 1
        if where and not need_cols([k for k, _ in where], "where"):
            return 1
        # 追加行
        if appends:
            r = ws.max_row + 1
            for k, v in appends:
                ws.cell(row=r, column=colmap[k] + 1, value=to_val(v))
            plan["ops"].append({"op": "append", "row": r, "cells": {k: v for k, v in appends}})
        # 改值 / 清空 / 删行（可多行命中）
        if where or sets or clears or args.delete:
            if not where:
                print(json.dumps({"error": "set 模式的 --set/--clear/--delete 必须配 --where 指定行"}, ensure_ascii=False))
                return 1
            hits = []
            for ri in range(hidx + 1, len(rows)):
                if all(norm(rows[ri][colmap[k]]) == norm(v) for k, v in where):
                    hits.append(ri)
            if not hits:
                print(json.dumps({"plan": plan, "note": "没有命中行，未改动"}, ensure_ascii=False))
                return 0
            if args.delete:
                for ri in sorted(hits, reverse=True):
                    ws.delete_rows(ri + 1)
                    plan["ops"].append({"op": "delete", "excel_row": ri + 1})
            else:
                for ri in hits:
                    changes = {}
                    for k, v in sets:
                        ws.cell(row=ri + 1, column=colmap[k] + 1, value=to_val(v))
                        changes[k] = v
                    for c in clears:
                        ws.cell(row=ri + 1, column=colmap[c] + 1).value = None
                        changes[c] = None
                    plan["ops"].append({"op": "update", "excel_row": ri + 1, "changes": changes})
    else:  # clear
        where = parse_pairs(args.where) if args.where else []
        if args.delete:
            if not need_cols([k for k, _ in where], "where"):
                return 1
            hits = []
            for ri in range(hidx + 1, len(rows)):
                if all(norm(rows[ri][colmap[k]]) == norm(v) for k, v in where):
                    hits.append(ri)
            for ri in sorted(hits, reverse=True):
                ws.delete_rows(ri + 1)
                plan["ops"].append({"op": "delete", "excel_row": ri + 1})
        elif clears:
            if not need_cols(clears, "clear"):
                return 1
            hits = []
            for ri in range(hidx + 1, len(rows)):
                if any(norm(rows[ri][colmap[c]]) != "" for c in clears):
                    hits.append(ri)
            for ri in hits:
                for c in clears:
                    ws.cell(row=ri + 1, column=colmap[c] + 1).value = None
                plan["ops"].append({"op": "clear", "excel_row": ri + 1, "cols": clears})
        else:
            print(json.dumps({"error": "clear 模式要 --delete 或 --clear 列名"}, ensure_ascii=False))
            return 1

    if args.dry_run:
        out = dict(plan)
        out["dry_run"] = True
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    bk = BACKUP_DIR / ("%s__%s__%s.xlsx" % (
        dt.datetime.now().strftime("%Y%m%d_%H%M%S"), fpath.stem, args.sheet.replace("/", "_")))
    shutil.copy2(fpath, bk)
    wb.save(fpath)
    out = dict(plan)
    out["saved"] = True
    out["backup"] = bk.name
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print("下一步: py 检索工具\\db.py rebuild")
    return 0


if __name__ == "__main__":
    sys.exit(main())
