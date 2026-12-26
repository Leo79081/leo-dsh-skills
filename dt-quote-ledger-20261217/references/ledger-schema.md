# 台账结构·XML 写入参考

## 工作簿

- 路径：`D:\同步文件小新20260627\东泰 桌面20260712\A 报价成本计算 回款 侯梦园20260522.xlsx`
- 10 个包条目外的附属：pivotCache/pivotTables/drawings/media，重写 zip 时逐条原样搬。
- 主 sheet：`Leo报价&订单汇总` = `xl/worksheets/sheet1.xml`。
- 表头第 1 行；第 2 行是公式说明行（不是数据）；数据第 3 行起，截至 2026-12-16 末行 **438**。
- 一条记录 = 一个贸易条款 × 一个数量档。

## 31 列

| 列 | 含义 | 写法 |
|---|---|---|
| A | 回款发货日期（实际常是备注） | 手工；如 `USP普粉（远邦谢秋红询）` |
| B | 询单日期 | Excel 序列号（1899-12-30 起），格式 `yyyy/m/d` |
| C | 国家 | 文本，如 印尼 |
| D | 品名 | 必须与 AC 列完全一致 |
| E | 终端 | 如 IFARS |
| F | 代理客户 | 如 `远邦 谢秋红`、`SSN`、`直接对接` |
| G | 合同号/实际存贸易条款 | 如 `FOB Shanghai`、`CIF Sea Jakarta LCL` |
| H | 数量 kg | 数字 |
| I | 单价 USD/kg | 数字 |
| J | 汇率 | 当日中间价 |
| K | `=I*J` | 公式 |
| L | `=K*1.13` | 公式 |
| M | `=VLOOKUP(D,$AC$6:$AG$62,4,FALSE)` 大纲吨位价 | 公式（4=AF 列） |
| N | `=I*H` | 公式 |
| O | `=K*H` | 公式 |
| P | 运杂费 RMB（整票） | 手工 |
| Q | `=P/J` | 公式 |
| R | `=Q/H` | 公式 |
| S | 佣金（废弃） | 留空，不写 |
| T | `=K*H*1.13-P` | 公式 |
| U | `=T/H` | 公式 |
| V | `=U/J` | 公式 |
| W | 提成比例 | 0.01（或 0.004） |
| X | 外贸系数 | 1（或 0.95） |
| Y | `=W*T*X*0.8` | 公式 |
| Z | `=I*H-Q` | 公式 |
| AA | 报价时运费 RMB | 多数空 |
| AB | 目的港 DG 费用 USD | 多数空 |

AC:AG（第 2 行表头，第 6–62 行数据，可能有多行同品名，取范围内第一条）：
`AC 产品名称 | AD 销售数量(T) | AE 单价(万元) | AF 吨位价 CNY/kg | AG 销售金额(万)`

注意：M 列历史有 7 行把区间写成 `$AC$6:$AG$44`（行 39/40/41/53/152/153/259），新行一律用 `$AC$6:$AG$62`。

## 样式索引（2026-12 新样式组）

```
A=246  B=247  C=247  D=248  E=249  F=248  G=250  H=251  I=252  J=253
K=254  L=255  M=256  N=257  O=257  P=258  Q=259  R=259  S=260  T=261
U=262  V=263  W=264  X=265  Y=266  Z=266  AA=239  AB=84
```

新行 row 属性：`<row r="{n}" s="41" customFormat="1" hidden="1" customHeight="1" spans="1:33">`；表未筛选时可去掉 hidden。

## 写入机制（scripts/ledger.py 已实现）

1. 写入前 `open(path,'r+b')` 探测占用；被 WPS/Excel 打开会 PermissionError → 告知用户关闭文件，不重试。
2. 备份 `xxx.写入前YYYYMMDD.xlsx`（重名加 `-2`）。
3. 读 `sharedStrings.xml`：建立 `text -> index`，已有文本复用，新文本追加 `<si><t>…</t></si>`（含首尾空格加 `xml:space="preserve"`），`count` += 新增引用数、`uniqueCount` += 新增 si 数。
4. 在 `</sheetData>` 前插入新 `<row>`：A/B/C/D/E/F/G/H/I/J 为值单元，K..Z 按公式+缓存值，P 给了才有 P/Q/R（否则三个空样式格）。
5. 同步 ref：`<dimension ref="A1:AN{n}">`、`<autoFilter ref="A1:AB{n}">`、`<sortState ref="A2:AB{n}">`（只改末行号，遇到更大范围自动以新行号为准）。
6. 校验：`zipfile.testzip()`、`ElementTree.fromstring` 两个 XML、逐行字符串比对其余 `<row>` 零变化、`t="e"`/`#REF!` 计数未增加。
7. 写临时件后 `os.replace` 回原路径（写回前关闭读句柄）。

## 历史异常（不要跟随）

- A 列不是日期（`202506`、`订单`、中文备注混写）。
- G 列 76% 存条款。
- K 列 13 行手填常量、L/R/Z 个别手填。
- S 列全空；AH–AN 无表头无内容，禁止写。
- 当前表处于筛选态（如 12-16 为 C=印尼 AND D=双氯芬酸钠），隐藏行 354，新行需 `hidden="1"`。

## payload（append 的 JSON 输入）

```json
{
  "remark": "USP普粉（远邦谢秋红询）",
  "date": "2026-12-16",
  "country": "印尼",
  "product": "双氯芬酸钾",
  "terminal": "IFARS",
  "agent": "远邦 谢秋红",
  "terms": "FOB Shanghai",
  "qty": 2500,
  "price": 8.0,
  "fx": 6.7061,
  "freight": 1000,
  "w": 0.01,
  "x": 1,
  "hidden": true
}
```
可省：remark / freight（省则 P/Q/R 空）/ w（默认 0.01）/ x（默认 1）/ hidden（默认按表是否筛选自动）。
