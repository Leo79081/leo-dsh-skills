# -*- coding: utf-8 -*-
"""片段 → 中转稿合并器｜dt-market-capacity-20261224 bundled 工具
用法：py merge_draft.py <片段目录或文件列表逗号分隔> <输出中转稿路径>
合并铁律：数字覆盖数字；「未披露」占位不覆盖已有数字（保海关/IMS 实测值）
"""
import re, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

WS = sys.argv[1] if len(sys.argv) > 1 else r"D:\同步文件小新20260627\东泰DSH20261212\dt项目梳理20261218"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(WS, "市场品种容量_中转稿_test.md")
FRAGMENTS = sys.argv[3:] if len(sys.argv) > 3 else [
    "_frag_印尼.md", "_frag_马来.md", "_frag_日本.md", "_frag_缅柬.md",
    "_frag_五国小.md", "_frag2_缅柬海关.md", "_frag2_马来海关.md", "_frag2_印尼补缺.md",
    "_frag3_印尼商业化.md", "_frag3_马来商业化.md", "_frag3_日本商业化.md", "_frag3_四国商业化.md",
]

def parse(path):
    out, market = {}, None
    for line in open(path, encoding='utf-8'):
        s = line.strip()
        m = re.match(r'^#{1,2}\s*(\S+?)\s*(?:提取片段)?\s*$', s)
        if m and not s.startswith('|'):
            market = m.group(1)
            continue
        if s.startswith('|') and market and '---' not in s:
            cells = [c.strip() for c in s.strip('|').split('|')]
            if len(cells) >= 5 and cells[0] not in ('品种', '市场'):
                out[(market, cells[0])] = cells[1:5]
    return out

def num(s):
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

merged, order = {}, []
for fn in FRAGMENTS:
    p = fn if os.path.isabs(fn) else os.path.join(WS, fn)
    if not os.path.exists(p):
        print("skip missing:", fn)
        continue
    for (mk, prod), vals in parse(p).items():
        qty = num(vals[0])
        usd = num(vals[2])
        old = merged.get((mk, prod))
        # 数字覆盖数字；「未披露」占位不覆盖已有数字
        if old is None or (qty is not None and (old[0] is None or qty != old[0])) or (usd is not None and (old[2] is None or usd != old[2])):
            if (mk, prod) not in merged:
                order.append((mk, prod))
            merged[(mk, prod)] = [qty, vals[1], usd, vals[3]]

header = """---
title: 市场-品种容量与提成汇总（中转稿）
date: 2026-12-24
tags: [DSH, market-product-review, type/capacity-summary, status/active]
检索时点: 2026-12-24
---

# 市场-品种容量与提成汇总（中转稿）

> 本文件是 xlsx 的单一数据源（中转稿）。改数据 → 重跑 md2xlsx_market_summary.py 即刷新。
> 需求量口径（用户裁定）：1. IMS 终端用量（主）｜2. 海关数据（辅，22E_海关数据areas）｜3. OB 库客户年需求量推定表（22F）｜4. 发货数量仅参考不作容量依据。
> 均价口径：SQL 报价记录（数据库）优先 > 梳理文件/海关数据。
> 五国推算表（推算口径）不采信；SQL 订单量不作为市场容量依据。
> 提取铁律：一个格子一个数字（区间取中值）；无数据写「未披露」，禁止编造。

## 一、主表数据（8市场 × 有数品种）
"""
lines_out, cur = [], None
for mk, prod in order:
    if mk != cur:
        lines_out.append(f"## {mk}")
        lines_out.append("| 品种 | 年需求量kg | 需求量口径说明 | 均价USD/kg | 均价来源说明 |")
        lines_out.append("|---|---|---|---|---|")
        cur = mk
    v = merged[(mk, prod)]
    lines_out.append(f"| {prod} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |")

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(header + "\n".join(lines_out) + "\n")
print("merged rows:", len(merged), "| markets:", sorted(set(mk for mk, _ in order)))
print("OUT:", OUT)
