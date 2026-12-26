---
name: dt-quote-ledger-20261217
description: "DT API export quote desk — turn a customer inquiry (customer + product + quantity) into a price recommendation, write the quote row into Leo's Excel ledger (A 报价成本计算 回款 侯梦园20260522.xlsx, sheet Leo报价&订单汇总), and save a quote record MD. Handles historical anchoring, exchange-rate restoration, FOB/CIF terms and freight, trader resale math, concession ladder, and ledger XML insertion. Trigger phrases: 报价、怎么报价、询单、报价单、写进报价单、写进台账、更新报价单, or a bare customer+product+quantity such as 'ifars 2500kg 双氯芬酸钾 报多少'; also 'quote this', 'add to my quote ledger'. Do NOT confuse with dt-quotation, which only formats an already-priced row into a client-ready table."
agent_created: true
---

# DT Quote Ledger — 报价到台账的一条龙

**接手**：先读 `场景\报价\场景私有记忆.md` 的 §〇。

## 用途

给「客户名 + 产品 + 数量」，产出：① 建议价与依据；② 台账新行（唯一写入通道 = 改 xlsx XML）；③ 报价记录 MD。
本技能只负责**定价建议 + 落账**；把已有价格排成给客户看的表格，用 `dt-quotation`。

## 固定路径

| 名称 | 路径 |
|---|---|
| 台账（报价单数据库） | `D:\同步文件小新20260627\东泰 桌面20260712\A 报价成本计算 回款 侯梦园20260522.xlsx` |
| 主表 | sheet `Leo报价&订单汇总`（sheet1） |
| 写前备份 | 同目录 `A 报价成本计算 回款 侯梦园20260522.写入前YYYYMMDD.xlsx`（已存在则加 `-2`/`-3`） |
| 报价记录 MD | `D:\小新 同步 截图 常用\Obsidain20261031\DT Obsidian\21 报价单20261207\<主题> YYYYMMDD-N.md` |
| 构建规范 | `…\21 报价单20261207\报价单构建规范 20261207-1.md` |
| 大纲吨位价笔记 | `…\21 报价单20261207\2027年大纲吨位价 20261210.md` |
| 记忆日志 | `D:\小新 同步 截图 常用\OBSIDIAN\DT Obsidian\.workbuddy\memory\YYYY-MM-DD.md`（append） |

## 输入

必需：客户/终端、产品（品名 + 药典/规格，D 列写法）、数量 kg。
可选（缺省自动补）：贸易条款（默认沿用该客户历史，无历史则 FOB Shanghai）、代理/联系人（F 列，如 `远邦 谢秋红`）、询单日期（默认今天）、汇率（当日中国外汇交易中心中间价，现查）、目标价/客户现价、COA/粒径/包装/目的港费用要求、贸易商转售口径。
只对**会改变价格结论**的缺口提问。

## 工作流程

### Step 0 — 读规范（可选）
需要列定义/自检清单时读 `报价单构建规范 20261207-1.md`；schema 与 XML 细节见 `references/ledger-schema.md`。

### Step 1 — 读台账历史
```
python scripts/ledger.py info
python scripts/ledger.py list --terminal IFARS --product 双氯芬酸钾
python scripts/ledger.py tonnage --product 双氯芬酸钾
```
（脚本只读解包 XML，因为该表组件写入会静默丢，且可能被 WPS 占用。不要用 sheet-agent / openpyxl。）
无匹配时放宽到 `--product` 单独查同品种、`--terminal` 单独查同客户。

### Step 2 — 定价（见 `references/pricing-rules.md`）
四级锚点，由高到低：① 同终端+同品种最近报价（优先同量级同条款）→ ② 同终端不同量档插值 → ③ 同国家同品种近期水位 → ④ 大纲吨位价（M 列，含税 CNY/kg，折 USD = M ÷ 1.13 ÷ J）。
必须同时做：**汇率还原**（旧报价按新汇率重算，补回汇率差，对客户口径为"人民币含税价持平"）、**双口径验证**（含税 CNY/kg vs 大纲价、净回款 T/H）、**防倒挂**（大批量 ≤ 小批量）。给出开价 / 一让 / 底线三档。

### Step 3 — 条款与运杂费
条款未指定先查该终端历史；无历史默认 `FOB Shanghai`。
FOB：P 沿用该客户历史整票 RMB（如 1000/1500）。CIF：按运费表折算 USD/kg 填 P；另记目的港/DG 费用（收货人承担，写进风险提示）。
汇率 J：当日中间价，用工具现查（web 搜索或 `date` + 查中国外汇交易中心），不用记忆值。

### Step 4 — 贸易商转售（询单经贸易商时）
用**同条款口径**算（FOB 对 FOB）：转售价 = 我方价 + 价差；给 +0.3/+0.4/+0.5 三档 → 整票毛利 USD、毛利率 → 折终端到岸价（FOB + LCL 0.2–0.3 USD/kg）→ 对比终端现供应商价。不得把我方 CIF 与对方 FOB 混算。

### Step 5 — 写台账
把结论填成 JSON（字段见 `references/ledger-schema.md` 的 payload 示例），然后：
```
python scripts/ledger.py append --payload payload.json --dry-run   # 先看算出来的 K..Z 和行号
python scripts/ledger.py append --payload payload.json             # 真写
```
脚本自动：检查文件是否被占用 → 备份 → 插 row（含公式与缓存值）→ 扩 dimension/autoFilter/sortState → sharedStrings 复用/追加 → 校验 zip/XML/既有行零改动 → 回写。
**禁止**：用 sheet-agent / openpyxl 写该文件；在 AH–AN 列写内容；写 S 列；手填 K/L/M/… 公式列。
若报占用（WPS/Excel 打开着）：请用户关闭窗口后重试，不要强杀进程。操作前提醒用户关掉 WPS 中的该文件。

### Step 6 — 输出答复
按固定结构：结论先行（单价 USD/kg + 条款 + 总价 USD + 有效期 2 周 + 汇率日期）→ 定价依据表（台账行号/日期/数量/单价/条款）→ 人民币口径（含税 vs 大纲、T、U）→ 让步阶梯 → 风险提示（撞单、COA 特殊要求、目的港费）→ 台账回读确认（行号、备份名、筛选态提醒）。

### Step 7 — 报价记录 MD
复制 `assets/quote-record-template.md` 填好，检查目录当天已有文件数（`<主题> YYYYMMDD-N.md`，N 接续）。含：结论、人民币口径、定价依据、转售测算（如有）、让步阶梯、台账入账列位、风险、状态。

### Step 8 — 记忆
append 当天 memory 日志：询单要素、结论、依据、入账行号、风险；结论写回场景记忆 §〇 / §五。跨场景结论写 Mnemon Documents（共享层），别复制进本文件。

## 硬规则

- 撞单必提示：该终端若已有代理注册/在跟（查同终端历史 F 列与项目笔记），写入前先提醒，不自行决定回绝。
- 最终报价由 Leo 拍板；技能只给建议价与依据。
- 有效期默认 2 周；汇率用当日中间价并在同一批内一致。
- `FOB` 时 P 按客户历史（如 IFARS 1000 RMB），规范中"FOB 的 P 与 R 留空"指无运费客户；以该客户历史为准。
- 新行在当前表有筛选/排序态时写 `hidden="1"`。
- 品名 D 必须与 AC:AG 表一致，否则 M 列 VLOOKUP 失效；脚本会先校验并拒绝未知品名。
