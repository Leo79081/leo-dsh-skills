# 东泰 HDT MSDS 模板规格（实测参数）

来源：2026-11-18 复刻 B 件 `HDT Diclofenac sodium MSDS - - Pharmaceutical.pdf`（10 页、EC 2020/878、MSDS NO. 301），
以多替诺雷 `HDT Dotinurad MSDS`（8 页）为落地样例。所有数值均可从 `assets/msds_en_template.py` 直接读到。

## 1. 文件与命名

| 项 | 值 |
|---|---|
| 英文正式版 | `HDT <INN> MSDS.docx` + 同名 `.pdf` |
| 中文版 | `HDT <中文品名> MSDS 中文版 YYYYMMDD.docx` |
| 典型存放 | `…\1-1 产品 价格 证照\1-1-1 主销产品\<品名>\`（早期品种在 `1-1-2 新产品\<品名>\`，以实际为准） |
| 页数 | 英文 8 页（视节 9 表格长度而定，7–9 页都正常） |

## 2. 版面（python-docx 设置）

| 参数 | 值 |
|---|---|
| 纸张 | A4 21.0 × 29.7 cm |
| 页边距 | 左 2.8 / 右 2.8 / 上 4.6（给页眉留位）/ 下 2.0 cm |
| 页眉、页脚距边缘 | 0.9 / 1.0 cm |
| 正文宽度 CONTENT_W | 15.4 cm |
| 字体 | Arial 10pt（`Normal` 样式），行距 1.0，段前段后 0 |
| 左侧缩进 IN / 值列 TAB | 0.95 cm / 7.8 cm（`TAB = Cm(7.8)`） |
| 节标题 sec_head | Arial 10.5pt 加粗，before 14（第 2 节 16），after 5，keep_with_next |
| 小节标题 sub | Arial 10pt 加粗，before 4–14，after 2，keep_with_next |
| 正文 body | 10pt，before 2，左缩进 0.95 cm |
| 标签 lab | 10pt 加粗，before 6 |

## 3. 页眉/页脚（苗总定稿信头，2026-12-18 起）

- 页眉：居中 logo PNG 宽 **5.61 cm**（`assets/logo.png`，苗总定稿「Dongtai Letter Head Format」模板的 image1.png，307×114 px，非重绘）
- 页脚：居中三行公司信息（英文版 Arial 8.5pt；中文版 Times New Roman/宋体 8.5pt）：
  ```
  HENAN DONGTAI PHARM CO., LTD.
  No. 2, East Kangtai Road, Tangyin County, Anyang City, Henan Province, China
  www.dongtaipharm.com
  ```
- 页眉内无 MSDS 号、无版本信息（在正文信息条）。

## 4. 封面（第 1 页顶部）

1. **信息条**：1 行 4 列无左右框线的表格（仅 top/bottom 边框 sz=4 即 0.5pt），
   列宽 `[3.63, 7.07, 2.2, 2.5]` cm（中文版用 `[3.63, 6.25, 2.2, 3.32]`，否则日期折行），
   内容 `MSDS NO.: 0342`（加粗）｜ `Dotinurad` ｜ `Version: 1.0` ｜ `Nov 18th, 2026`
2. 主标题 `SAFETY DATA SHEET` 居中 18pt 加粗，before 10 after 2
3. 副标题 `(According to Regulation (EC) No. 2020 878 )` 居中（原文如此：2020 878 之间无斜杠，保留 B 的写法）
4. 紧接 `SECTION 1: Identification of the substance/mixture and of the company/undertaking`

## 5. 16 节标题（英文版，逐字）

1. `SECTION 1: Identification of the substance/mixture and of the company/undertaking`
2. `SECTION 2: Hazards identification`
3. `SECTION 3: Composition/information on ingredients`
4. `SECTION 4: First aid measures`
5. `SECTION 5: Firefighting measures`
6. `SECTION 6: Accidental release measures`
7. `SECTION 7: Handling and storage`
8. `SECTION 8: Exposure controls/personal protection`
9. `SECTION 9: Physical and chemical properties` ← **强制新页**（`sec_head(..., before=0, pb=True)`）
10. `SECTION 10: Stability and reactivity`
11. `SECTION 11: Toxicological information`
12. `SECTION 12: Ecological information`
13. `SECTION 13: Disposal considerations`
14. `SECTION 14: Transport information`
15. `SECTION 15: Regulatory information`
16. `SECTION 16: Other information`

小节（1.1–16.x）命名与顺序以 `assets/msds_en_template.py` 为准，照抄不改名。

文末修订块（blank 14 之后）：
`Revision Date: <Mon DDth, YYYY>` / `Version: 1.0` / `Prepared by: Henan Dongtai Pharmaceutical Co.,Ltd`

## 6. Builder 函数（模板内置，直接用）

| 函数 | 作用 |
|---|---|
| `sec_head(text, before=14, pb=False)` | 一级节标题；`pb=True` 换页 |
| `sub(text, before, after=2)` | 二级小节标题 |
| `kv(label, value, before, indent=0)` | 标签 + 值；**悬挂缩进**：左 7.8+indent、首行 −7.8、tab stop 7.8 → 值换行自动对齐值列 |
| `body(text, before, indent=0.95, bold=False, size=10)` | 普通段 |
| `lab(text, before=6)` | 段内加粗小标签（如 `Inhalation`） |
| `blank(pt=8)` | 空段 |
| `grid(rows, widths, head_bold=False, size=9)` | 带框表：`borders` sz=6（0.75pt），`cantSplit` + 行间 `keep_with_next`；`rows` 元素可为 list 做多行 |
| `keep_together(tbl)` | 防表格跨页 |
| `borders(tbl, edges)` / `cell_margins(...)` / `fix_widths(tbl, widths)` | 底层 XML 工具 |

> 换行续行一律靠 `kv` 的悬挂缩进自动折行，**不要**手动拆 `body(indent=7.8)`（历史上拆错过）。
> 中文版对应：`kv` / `sub` 等同名（字体不同）。

## 7. 两张表格

| 表 | 位置 | 列宽 | 结构 |
|---|---|---|---|
| 第 3 节组分表 | 3.1 下方（blank 10 之后） | `[9.0, 4.2, 2.2]` cm | 头行 `Component / Classification / Concentration`，`head_bold=True`；单组分一行；后接 blank 10 + `For the full text of the H-Statements…` |
| 第 9 节理化表 | 9.1 下方 | `[7.7, 7.7]` cm | 无表头，20 行 `a)`–`t)`（外观、气味、pH、熔点、沸点、闪点、蒸气压…）；`allow_split` 视语言而定 |

英文版第 9 节整表不跨页（表前有 `page_break_before`）；中文版允许跨页（`allow_split=True`，**不要** `tblHeader`，否则会把 `a) 外观` 当表头重复）。

## 8. 中文版差异（`assets/msds_cn_template.py`）

| 项 | 英文版 | 中文版 |
|---|---|---|
| 正文 | Arial 10pt | 宋体 10.5pt（五号），西文 Times New Roman |
| 节标题 | Arial 10.5 bold | 黑体（微软雅黑类）加粗 11pt |
| 小节标题 | Arial bold | 黑体加粗 10.5pt |
| 段内标签 | Arial bold | 宋体加粗 |
| 封面标题 | SAFETY DATA SHEET | 安全技术说明书（黑体 20pt），副标题保留 EC 2020/878 溯源 |
| 16 节名 | SECTION n: … | 第 n 节：…（国标通行叫法） |
| 公司名 | Henan Dongtai Pharmaceutical Co.,Ltd / Henan Dongtai Pharm Co., Ltd. | 河南东泰制药有限公司 |
| 化学名 | IUPAC | `(3,5-二氯-4-羟基苯基)(1,1-二氧代-3(2H)-苯并噻唑基)甲酮` |
| 表内边距 | 默认 | 0.12 / 0.14 cm（否则三行文字贴框） |

## 9. 验收清单

- [ ] PDF 页数合理（英文 7–9）
- [ ] 第 1 页：logo 完整不切边（页眉居中 5.61cm）、页脚公司信息三行居中、信息条 4 列不折行、标题副标题、1.1–1.4 对齐
- [ ] 第 2 页：第 3 节表格内容不出框、不切字
- [ ] 第 4 页结束在 7.3 / 第 8 节之后，第 5 页顶为 `SECTION 9`
- [ ] 第 9 节 20 行表格 a)–t) 完整、不被切
- [ ] 全文搜不到旧品种残留（品名、CAS、旧编号、旧日期）
- [ ] 页脚修订块（日期/版本/编制单位）在末页
- [ ] Word 与 PDF 内容一致（改过 Word 而没重导 PDF 是最常见不同步）
