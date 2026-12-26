---
name: leo-ob-index-20261224
description: 扫描 Obsidian 资料库，生成「叶级机器可读」目录索引清单（供 AI 或人工快速定位资料位置），也用于刷新已有索引。触发场景：用户说「OB索引」「索引清单」「刷新索引」「更新OB知识库索引」「建索引」，或要给另一个 AI 提供资料库导航清单。关键词：OB索引、索引清单、叶级目录、刷新索引、知识库导航。
agent_created: true
---

# OB 索引清单生成（Obsidian 叶级目录索引）

扫描 Obsidian 库的全部目录（直到最底层子文件夹），产出**机器可读**的 Markdown 索引：缩进嵌套列表 + md 计数 + 叶目录标记，供另一个 AI 按「读法约定」解析定位资料。**整个流程由脚本生成，不手写清单。**

## 默认路径（DT Obsidian 库）

| 项 | 值 |
|---|---|
| 库路径 `$root` | `D:\小新 同步 截图 常用\Obsidain20261031\DT Obsidian` |
| 输出文件 `$t` | `$root\0_Doc_BASE\OB 索引md 20261217\OB索引清单 20261217.md` |
| 系统目录 | `.obsidian` / `.workbuddy`（工具数据）不列入树 |

换库时只改 `$root` 与 `$t`，其余不动。

## 输出格式规范（写进文档头部的「读法约定」）

- 缩进 2 空格 = 深一层；`-` 开头 = 目录节点
- `` `目录名/` `` = 目录全名（叶目录即最底层子文件夹）
- `[N md]` = 该目录**子树内** md 份数（含子目录）
- `←叶` = 叶目录（无子目录，已到最底层）
- 文档头部必带：检索时点（写入时 Asia/Shanghai 时间）、库路径、规模（md 总数 + 附件数）、读法约定

## 流程

### 1 扫描（递归目录树 + md 计数）

```powershell
$root = "<库路径>"
$out = New-Object System.Collections.Generic.List[string]
function Count-Md($p) { (Get-ChildItem $p -Filter *.md -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object).Count }
function Has-Sub($p) { (Get-ChildItem $p -Directory -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '^\.(obsidian|workbuddy)$' } | Measure-Object).Count -gt 0 }
function Walk($dir, $depth, $name) {
  $md = Count-Md $dir; $leaf = -not (Has-Sub $dir)
  $pad = '  ' * $depth; $code = '`' + $name + '/`'; $suffix = ''
  if ($leaf) { $suffix = ' ←叶' }
  $out.Add("$pad- $code [$md md]$suffix")
  if (-not $leaf) {
    $subs = Get-ChildItem $dir -Directory -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '^\.(obsidian|workbuddy)$' } | Sort-Object Name
    foreach ($s in $subs) { Walk $s.FullName ($depth+1) $s.Name }
  }
}
$top = Get-ChildItem $root -Directory -Force | Where-Object { $_.Name -notmatch '^\.(obsidian|workbuddy)$' } | Sort-Object Name
foreach($t0 in $top){ Walk $t0.FullName 0 $t0.Name }
$total = (Get-ChildItem $root -Filter *.md -Recurse -File -Force | Measure-Object).Count
($out -join "`n") | Out-File "$env:TEMP\ob_leaf.txt" -Encoding utf8
Write-Host "dirs: $($out.Count), total md: $total"
```

### 2 组装文档（头部 + 叶清单 + 尾部）

- **头部**：frontmatter（type: 索引 / 日期 / tags 含「机器可读」）+ 检索时点 + 库路径 + 规模 + 读法约定 + `## 1 全库目录清单（叶级）`
- **叶清单**：第 1 步的 `$env:TEMP\ob_leaf.txt` 全文（.NET 读，剥 BOM）
- **尾部**（固定五节，按库实际调整入口表）：`## 2 关键入口文件`（双链表）、`## 3 架构规则（AI 定位资料时必读）`、`## 4 同级资料库`、`## 5 维护约定`

**写入必须用 .NET（编码铁律见下）**：`[System.IO.File]::WriteAllText($t, $header + $leaf + "`n" + $footer, (New-Object System.Text.UTF8Encoding $false))`

### 3 刷新模式（库已变，重跑）

1. 重跑第 1 步，新旧两份叶清单 diff（`Compare-Object`，先归一化 `[N md]` 与 `←叶` 再比），向用户报告增删变化
2. 重跑第 2 步，检索时点更新为当前时间
3. 不需要逐条向用户确认，直接刷新并汇报差异

### 4 验收（必做）

- 抽读头部 / 中部 / 尾部三段，确认无乱码
- 计数核对：`←叶` 数 = 叶目录数；`total md` 与头部声明一致
- 乱码检测：读全文后 `$c.Contains([char]0xFFFD)` 应为 False

## 编码铁律（Windows 中文环境血的教训）

1. **pwsh 的 `Out-File -Encoding utf8` 写 BOM；`Get-Content` 读无 BOM UTF-8 中文会按 GBK 误读 → 乱码**。组装文档全程用 .NET：`[System.IO.File]::ReadAllBytes` + `[System.Text.Encoding]::UTF8.GetString`，写入用 `WriteAllText` + `UTF8Encoding($false)`（无 BOM）
2. 临时叶清单文件读取时 `.TrimStart([char]0xFEFF)` 剥 BOM
3. PowerShell 内联脚本里**不要**用 `$(if(...){...})` 内插进双引号字符串（ParserError），先算好变量再拼
4. 发现乱码按 Fix Root Causes 整文件重建，不打补丁

## 样例（DT Obsidian，2026-12-18）

- 交付：`OB索引清单 20261217.md`（同名文件就地刷新，30.1 KB / 577 行）
- 规模：498 目录（叶 381）、md 2487 份
- 刷新差异：报价单 3→5、产品区 280→291、日本 CBC 197→198、新增 `柬埔寨终端/` 叶目录
- 架构规则节内容（DT 库）：22X 市场区同构（22X1 品种横向 / 22X2 项目纵向 / 22X3 画像 / 22X4 法规 / 22X5 运费）、横纵分工与「客户口述 > 海关/IMS」优先级、命名公式、落位五问、数据层外置（海关 22E / 竞对 22G / 容量 22H）
