---
name: leo-dt-db-20261220
description: 东泰数据库读写技能：读取客户/品种信息并按用户要求汇总梳理，以及对 Excel 源文件增删信息后重建库。触发词：东泰数据库、查客户、SQL、汇总梳理、增删 Excel 信息、改 Excel。
---

# 东泰数据库读写（leo-dt-db-20261220）

工作目录：`D:\同步文件小新20260627\东泰20260712\0东泰数据库20261220`
库文件：`东泰数据库.db`（SQLite，9 个 xlsx 汇总，82 表 / 11,067 行）
工具：`检索工具\db.py`（只读查询 + rebuild）。**不要改 db.py。**

## 0. 环境铁律（每次先做）

- Python 用 `py` 启动器（PATH 里的 python.exe 是微软商店假桩，无输出）。
- 中文输出先设：`$env:PYTHONIOENCODING='utf-8'`。
- 命令模板：`py 检索工具\db.py <子命令>`，加 `--json` 拿机器可读输出。

## 1. 读：找信息、看结构、汇总梳理

```bat
py 检索工具\db.py search 关键词 [--table 表关键词] [--json]   :: 全文检索（≥3字符走FTS，短词走LIKE）
py 检索工具\db.py schema 表关键词 [--json]                   :: 字段、类型、样例值
py 检索工具\db.py sql "SELECT ..." [--json]                   :: 聚合/筛选（价格、数量等数字必须走 SQL）
```

- 表名 = `文件前缀_工作表名`；每表带 `_file`/`_sheet`/`_row` 溯源列，命中后按 `_row` 回原表核对。
- 全文索引只收**文本**单元格；数字、日期、价格用 SQL。
- 已知客户实体（如 SQUARE 等）在库里只有目标客户记录时，报价/出货表查无记录属正常，汇总时如实说明。
- 汇总梳理流程：search 定位 → schema 定字段 → SQL 聚合 → 按用户要求的维度（国家/品种/业务员/时间）出 Markdown；默认对话框输出，用户指定目录时写文件并按其命名惯例。

## 2. 写：Excel 源文件增删信息

铁律顺序：**改 xlsx → rebuild → 验证**。SQL `--write` 改库会被下次 rebuild 盖掉，只用于临时查询，不作为正式改法。

用本技能目录下的 `xlsx_edit.py`（自动留备份，支持 --dry-run），技能目录为 `C:\Users\Jerry Smith\.dsh\skills\leo-dt-db-20261220\`：

```bat
py "C:\Users\Jerry Smith\.dsh\skills\leo-dt-db-20261220\xlsx_edit.py" set --file "文件.xlsx" --sheet "工作表" --append "品名=别嘌醇,数量=100"   :: 增加一行
py "C:\Users\Jerry Smith\.dsh\skills\leo-dt-db-20261220\xlsx_edit.py" set --file "文件.xlsx" --sheet "工作表" --where "品名=别嘌醇" --set "单价USD=34"  :: 改单元格
py "C:\Users\Jerry Smith\.dsh\skills\leo-dt-db-20261220\xlsx_edit.py" clear --file "文件.xlsx" --sheet "工作表" --where "品名=别嘌醇" --clear "备注"    :: 清空单元格（删减信息）
py "C:\Users\Jerry Smith\.dsh\skills\leo-dt-db-20261220\xlsx_edit.py" clear --file "文件.xlsx" --sheet "工作表" --where "品名=测试" --delete                :: 整行删除
```

- `--where`/`--set`/`--append`/`--clear` 的值用 `列名=值`，多组逗号分隔；值里含逗号用 `--set '备注=甲,乙'` 单引号包裹。
- 动真文件前先带 `--dry-run` 看改动计划；确认后去掉 `--dry-run` 再执行（脚本会先把原文件备份到 `检索工具\_backup_xlsx\`）。
- 改完必须：`py 检索工具\db.py rebuild`（约 3.5 秒，旧库自动备份到 `检索工具\_backup\`），再用 search/sql 验证新数据已入库。
- openpyxl 保存会保留公式；带图表/透视表的表改动前先 dry-run 确认波及范围。
- **快照/备份类 xlsx（「写入前…」等）不要放根目录**——rebuild 会把它当独立数据源扫进来造成整表重复污染；一律放 `检索工具\_backup_xlsx\`（该目录不参与建库）。

## 3. 网页界面

`py 检索工具\db.py serve` 或双击 `启动检索.bat` → `http://127.0.0.1:8765/`（只读浏览/检索/SQL）。
