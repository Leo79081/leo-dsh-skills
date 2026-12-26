---
name: dt-msds-20261218
description: 为河南东泰（HDT / Dongtai）API 产品制作安全技术说明书（MSDS / SDS，EC 2020/878 东泰模板版），产出 Word（.docx）和 PDF；也用于修改已有 MSDS 的某节文字、还原改动、或产出中文翻译版。触发场景：用户给出「信息来源 A（URL）+ 参考格式 B（东泰既有 MSDS PDF）+ 输出目录 C」要求做某品种 MSDS；或对已有 MSDS 提出改某节、做中文版、核对 word/pdf 一致性。关键词：MSDS、SDS、安全技术说明书、安全数据表、东泰 MSDS、HDT MSDS。
agent_created: true
---

# DT MSDS 制作（东泰模板）

按 Selleckchem 一类外部 SDS 页的**内容** + 东泰既有 MSDS 的**版式**，用 python-docx 生成 A4、EC 2020/878 的 16 节安全技术说明书，转 PDF 并逐页验收。

## 输入（缺什么先问）

| 项 | 例 |
|---|---|
| A 信息来源 | `https://www.selleckchem.com/products/<slug>/msds.html` |
| B 参考格式 | 东泰既有 MSDS PDF（如双氯芬酸钠、别嘌醇） |
| C 输出目录 | `…\1-1 产品 价格 证照\1-1-1 主销产品\<品名>\` |
| D 自家 COA / 质量标准 | 取外观、批号（推出 MSDS NO.） |
| E 元数据 | MSDS NO.、Version（通常 1.0）、日期 |

## 必问的三件事（用选项一次问清）

1. **MSDS NO.**：东泰按 3–4 位编号（双氯芬酸钠 301）。新品号建议取自家 COA 批号前 4 位（例：批号 `0342260401-1` → `0342`），但必须让用户确认，不自行拍板。
2. **危险性分类**：默认沿 A 的「Not classified as a hazardous substance or mixture」（2.2 无象形图、无信号词，14 节全 Not applicable）。不要自作主张补 Acute Tox. 4 之类分类。
3. **7.2 储存条件**：默认用四句通用仓储（cool, dry and well-ventilated / tightly closed / light and moisture / incompatible materials），**不写温度**。`-20 °C`、惰性气体包装属科研试剂口径，仅当用户明确要求「API 工业化储存」时才写，且要确认。

## 环境

- 解释器：`C:\Users\Jerry Smith\.workbuddy\binaries\python\versions\3.13.12\python.exe`
- 依赖（pdfplumber、python-docx、Pillow）在 `…\python\envs\default\Lib\site-packages`；脚本已内置 ImportError fallback，无需再手动 insert
- Word COM 可用（Word 12.0），PowerShell 导出 pdf
- 工作目录建议建 `D:\tmp_msds`（不用个人目录、不在同步盘里存中间产物）

## 流程

### 0. 侦察
- 列输出目录、确认 B 路径存在；查 B 是否是扫描件（跑 `scripts/pdf2png.py` 看每页 `chars=`，若极低 = 扫描图，**别**再尝试 extract_text）。
- 渲染参考页后逐页看图确认版式（信息条位置、标题、表格样式）。

### 1. 抓 A
用网页抓取工具拿 Selleck 页全文，保存原文以便核对。Selleck 的 SDS 通常按 16 节平铺在同一页。

### 2. 读自家数据
- 读 COA：外观表述（→ 9.1 外观）、批号（→ MSDS NO. 候选）
- 读质量标准：贮藏、含量口径（防止与 COA 冲突）
- 化学名、CAS、分子式、MW 与历史报关笔记/PubChem 核对（CAS 别抄错：游离碱/盐/水合物各不相同）

### 3. 生成 docx
```bash
# 把模板和 logo 拷到工作目录
cp <skill>/assets/msds_en_template.py <work>/
cp <skill>/assets/logo.png <work>/
# 改 msds_en_template.py 里的数据段（16 节）和 OUT 默认名，然后：
python <work>/msds_en_template.py "<C>/HDT <INN> MSDS.docx"
```
模板 = 完整可运行样例（多替诺雷实数据），改数据即可。
**别改**版面常量与 builder 函数，除非确实要新建模板。

### 4. 转 PDF
```powershell
powershell -ExecutionPolicy Bypass -File <skill>/scripts/export_pdf.ps1 `
  -Src "<C>/HDT <INN> MSDS.docx" -Dst "<C>/HDT <INN> MSDS.pdf"
```
看到 `EXPORT OK` 即成功；`Quit()` 后的 RPC 报错可忽略。

### 5. 验收（必做）
- `pdf2png.py <出来的pdf> <tmp> 120` → 逐页看图：
- P1：logo 不切边（页眉居中 5.61cm，苗总定稿信头）；页脚公司信息三行居中；信息条 4 列不折行；`SAFETY DATA SHEET` + 副标题；1.1–1.4 的 label/value 对齐（值换行也须对齐值列）
  - P2：3.1 组分表不出框、不切字
  - SECTION 9 所在页：表 20 行 a)–t) 完整；前后页断点无孤儿标题
  - 末页：`Revision Date / Version / Prepared by` 三行齐全
- 文本校验：新 docx 里搜不到旧品种名/CAS/编号；章节数 = 16
- 详表见 `references/template-spec.md` §9

### 6. 交付 & 记录
- 两个文件一起交付（docx + pdf）；把方法、编号、判断点追加进当天项目记忆
- 交付说明里明确：数据只来自 A（单源），外观取自自家 COA，危险性分类沿 A

## 数据规则（红线）

| 规则 | 说明 |
|---|---|
| 单源 | 全文事实只来自 A。A 没给的写 `No data available`，**不编数** |
| 外观 | 优先用自家 COA 的表述（例：`white to pale yellowish-white crystalline powder`），不抄 A 的笼统 `solid powder` |
| 运输 | 14 节跟 2 节判定走；非危险品 → UN / class / PG 全 `Not applicable`，运输名称 `Not regulated as dangerous goods` |
| 无数据项 | 9.1 逐项（闪点、蒸气压…）写 `No data available`；9.2 只写 TPSA 之类有出处的数 |
| 同义词 | 用 A 的可检索名称（FYU-981 + IUPAC 名），`kv` 自动换行，不要手动拆行 |
| 中文版 | 英文版才是正式对外版本；中文版只是翻译件。公司名 `河南东泰制药有限公司`；化学名用 `(3,5-二氯-4-羟基苯基)(1,1-二氧代-3(2H)-苯并噻唑基)甲酮` |

## 修改已有 MSDS

- **改局部文字**：用本地 Office 编辑通道（editor_sdk）：`doc_find` 定位 → `doc_find_and_replace` → `doc_find` 校验 → `save_file`。保存后重新导出 PDF（若用户要）并逐页对图。
- **若保存报 `[10201] file is occupied`**：WPS 正开着该文件。**不要** `taskkill /F`。用 `taskkill //PID <wps pid>`（不带 /F，等于发 WM_CLOSE 让窗口正常关），等 2–3 秒释放 `~$` 锁后再 `save_file`。
- **还原改动**：同样用 replace 把新文字换回原文；还原后用文本搜索确认新增词（如 `-20 °C`、`nitrogen`）已消失，并核对页面位置是否回到原状态。
- **Word 与 PDF 一致性**：只改了 docx 就要么重导 PDF，要么明确告知用户 PDF 仍是旧版。

## 常见坑

1. **B 是扫描件**：`extract_text()` 返回空/极少；一律渲染成图看版式。logo 已换成苗总定稿信头模板的 logo（`assets/logo.png`，307×114 px，页眉居中 5.61cm，公司信息三行在页脚）；旧的 B 件裁切框 `(270,41,324,98)` 仅历史参考。
2. **表格跨页**：`grid()` 已内置 `cantSplit` + 行间 `keep_with_next`；第 9 节标题带 `page_break_before=True`。新加表格别漏 `keep_together`。
3. **续行对不齐**：用 `kv()` 的悬挂缩进（左 7.8cm + 首行 −7.8cm + tab stop 7.8cm），**不要**另起 `body(indent=7.8)`。
4. **PowerShell 脚本编码**：PS 5.1 读 BOM-less UTF-8 中文会 ParserError → `.ps1` 只写 ASCII。已在 `export_pdf.ps1` 遵守。
5. **WPS 占用**：见上「修改已有 MSDS」。
6. **中文版分页**：第 9 节表允许跨页（`allow_split=True`）且**不要** `tblHeader`（否则 `a) 外观` 会被当表头重复）。顶部信息条第 4 列 ≥3.3cm，否则「2026年11月18日」折行。
7. **Word 导出 RPC 报错**：`Quit` 报 RPC 常是假报警，只要先出现 `EXPORT OK` 就成功。
8. **单源合规**：不要从 ChemicalBook/TargetMol 等处补数据进正式版——A 没给的宁缺（`No data available`）也不要在不同源之间拼凑理化值。

## 资源

| 路径 | 说明 |
|---|---|
| `assets/msds_en_template.py` | 英文版完整模板（多替诺雷实数据，可直接运行）；改数据段 + `OUT` 默认名 |
| `assets/msds_cn_template.py` | 中文版模板（宋体 10.5pt / 黑体标题 / TNR 西文） |
| `assets/logo.png` | 东泰页眉 logo（苗总定稿信头，5.61cm 宽居中）；页脚公司信息三行由模板自带 |
| `scripts/export_pdf.ps1` | Word COM → PDF（只读打开，不产生锁文件） |
| `scripts/pdf2png.py` | PDF → PNG 逐页渲染，输出页数/尺寸/文本字数（看扫描件靠它） |
| `references/template-spec.md` | 版面参数、页眉、16 节标题、builder 函数、两张表、中文版差异、验收清单 |

## 样例（多替诺雷，2026-11）

- 交付：`HDT Dotinurad MSDS.docx` / `.pdf`（8 页）+ `HDT 多替诺雷 MSDS 中文版 20261119.docx`
- MSDS NO. 0342 ｜ Version 1.0 ｜ Nov 18th, 2026
- 数据：CAS 1285572-51-1、C14H9Cl2NO4S、MW 358.20、log Pow 2.9、TPSA 83.1 Å²
- 判定：未分类危险品 → 无象形图/无信号词；14 节 Not applicable
- 外观（自家 COA）：white to pale yellowish-white crystalline powder
- 储存 7.2：四句通用仓储（曾改 API 工业口径后按用户要求还原）
