# leo-skill-inventory-20261222 — skill 清单扫描脚本
# 扫描用户级 + 各工作区 + 插件捆绑 skill，重写本机Skill清单.md，同步 Obsidian 副本，打印差异。
# 用法：powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<本目录>\scan.ps1"

$ErrorActionPreference = 'Stop'

# --- 路径推导（勿硬编码工作区相关路径）---
$SkillDir  = $PSScriptRoot
$WsRoot    = (Get-Item (Join-Path $SkillDir '..\..\..')).FullName
$ListFile  = Join-Path $WsRoot '本机Skill清单.md'
$BFile     = 'D:\小新 同步 截图 常用\Obsidain20261031\DT Obsidian\0_Doc_BASE\workhome 20261102\DT3 DTLEO-Skill 20261210\Skills 清单 20261217\本机Skill清单 20261219.md'
$UserSkills  = 'C:\Users\Jerry Smith\.dsh\skills'
$PluginSkills = 'C:\Users\Jerry Smith\.dsh\profiles\desktop\node_modules\dsh-memory-evolve\skills'

# --- 提取单个 skill 的描述 ---
function Get-SkillDesc($file) {
    $lines = Get-Content $file -Encoding UTF8 -TotalCount 60
    $inFm = $false; $i = 0
    while ($i -lt $lines.Count) {
        $l = $lines[$i]
        if ($l.Trim() -eq '---') {
            if ($inFm) { break } else { $inFm = $true; $i++; continue }
        }
        if ($inFm -and $l -match '^description:') {
            $val = $l.Substring(12).Trim().Trim('"').Trim("'")
            if ($val -eq '>-' -or $val -eq '|' -or $val -eq '>') {
                $parts = @(); $i++
                while ($i -lt $lines.Count -and $lines[$i] -match '^\s+\S') { $parts += $lines[$i].Trim(); $i++ }
                $val = ($parts -join ' ')
            }
            return $val
        }
        $i++
    }
    return ''
}

function Sanitize($s) {
    if ($s.Length -gt 120) { $s = $s.Substring(0, 120) + '...' }
    return ($s -replace '\r?\n', ' ' -replace '\|', '\|')
}

# --- 扫描一个来源 ---
function Get-SkillRows($path, $tag) {
    if (-not (Test-Path $path)) { return @() }
    $out = @()
    foreach ($d in Get-ChildItem $path -Directory) {
        $f = Join-Path $d.FullName 'SKILL.md'
        if (-not (Test-Path $f)) { continue }
        $desc = Get-SkillDesc $f
        if (-not $desc) { $desc = '(no description)' }
        $out += [pscustomobject]@{ Tag = $tag; Name = $d.Name; Desc = Sanitize $desc; Date = $d.LastWriteTime.ToString('yyyy-MM-dd HH:mm') }
    }
    return $out
}

# --- 收集全部 ---
$rows = @()
$rows += Get-SkillRows $UserSkills '用户级'
foreach ($w in Get-ChildItem (Split-Path $WsRoot) -Directory) {
    $s = Join-Path $w.FullName '.dsh\skills'
    $rows += Get-SkillRows $s "WS:$($w.Name)"
}
$rows += Get-SkillRows $PluginSkills '插件捆绑'

# --- 去重：工作区级同名于用户级的加备注 ---
$userNames = @($rows | Where-Object { $_.Tag -eq '用户级' } | ForEach-Object { $_.Name })

# --- 分组 ---
function Group-User($name) {
    if ($name -like 'dt-*')  { return '东泰业务与场景（用户级）' }
    if ($name -like 'leo-*') { return 'LEO 工作台通用（用户级）' }
    if ($name -like 'matt-*'){ return 'matt-*（Matt Pocock 工程技能集，用户级）' }
    if ($name -like 'pstack-*') { return 'pstack-*（poteto 技能集，用户级）' }
    if ($name -like 'ob-*')  { return 'Obsidian（用户级）' }
    return '其他（用户级）'
}

# --- 旧版差异 ---
$oldMap = @{}
if (Test-Path $ListFile) {
    foreach ($l in Get-Content $ListFile -Encoding UTF8) {
        if ($l -match '^\| ([^|]+) \|.*\| (\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?) \|$') { $oldMap[$Matches[1].Trim()] = $Matches[2] }
    }
}
$newMap = @{}
foreach ($r in $rows) { if (-not $newMap.ContainsKey($r.Name)) { $newMap[$r.Name] = $r.Date } }

$added   = @($rows | Where-Object { -not $oldMap.ContainsKey($_.Name) } | ForEach-Object { $_.Name })
$removed = @($oldMap.Keys | Where-Object { -not $newMap.ContainsKey($_) })
$changed = @($rows | Where-Object { $oldMap.ContainsKey($_.Name) -and $oldMap[$_.Name] -ne $_.Date } | ForEach-Object { "$($_.Name)：$($oldMap[$_.Name]) -> $($_.Date)" })

# --- 生成 MD ---
$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine('# 本机 Skill 清单')
[void]$sb.AppendLine('')
$today = (Get-Date).ToString('yyyy-MM-dd')
$nUser  = @($rows | Where-Object { $_.Tag -eq '用户级' }).Count
$nWs    = @($rows | Where-Object { $_.Tag -like 'WS:*' }).Count
$nPlug  = @($rows | Where-Object { $_.Tag -eq '插件捆绑' }).Count
$nTotal = @($rows | ForEach-Object { $_.Name } | Select-Object -Unique).Count
[void]$sb.AppendLine("- 生成时间：$today")
[void]$sb.AppendLine("- 数据来源：用户级 ``C:\Users\Jerry Smith\.dsh\skills\``（$nUser 个，全机共享）+ 各工作区 ``.dsh\skills\``（$nWs 个）+ 插件捆绑 dsh-memory-evolve（$nPlug 个），合计 $nTotal 个（去重后）")
[void]$sb.AppendLine("- 「更新日期」= 该 skill 的 SKILL.md 目录最后修改日期")
[void]$sb.AppendLine("- 同步副本：``$BFile``（按需同步：以修改时间新者覆盖旧者，启用时更新一次即可，无需后台常驻）")
[void]$sb.AppendLine('')

function Append-Table($title, $items) {
    [void]$sb.AppendLine("## $title")
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine('| 名字 | 使用场景简介 | 更新日期 |')
    [void]$sb.AppendLine('|---|---|---|')
    foreach ($r in $items) {
        [void]$sb.AppendLine("| $($r.Name) | $($r.Desc) | $($r.Date) |")
    }
    [void]$sb.AppendLine('')
}

# 用户级分组
$g = '东泰业务与场景（用户级）'
Append-Table $g @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
$g = 'LEO 工作台通用（用户级）'
Append-Table $g @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
$g = 'matt-*（Matt Pocock 工程技能集，用户级）'
Append-Table $g @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
$g = 'pstack-*（poteto 技能集，用户级）'
Append-Table $g @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
$g = 'Obsidian（用户级）'
Append-Table $g @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
$g = '其他（用户级）'
$other = @($rows | Where-Object { $_.Tag -eq '用户级' -and (Group-User $_.Name) -eq $g } | Sort-Object Name)
if ($other.Count -gt 0) { Append-Table $g $other }

# 工作区级分组
$wsNames = @($rows | Where-Object { $_.Tag -like 'WS:*' } | ForEach-Object { $_.Tag.Substring(3) } | Select-Object -Unique | Sort-Object)
foreach ($ws in $wsNames) {
    [void]$sb.AppendLine("### $ws")
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine('| 名字 | 使用场景简介 | 更新日期 |')
    [void]$sb.AppendLine('|---|---|---|')
    foreach ($r in ($rows | Where-Object { $_.Tag -eq "WS:$ws" } | Sort-Object Name)) {
        $note = ''
        if ($userNames -contains $r.Name) { $note = '（用户级亦有一份同名）' }
        [void]$sb.AppendLine("| $($r.Name) | $($r.Desc)$note | $($r.Date) |")
    }
    [void]$sb.AppendLine('')
}

# 插件捆绑
Append-Table '插件捆绑（dsh-memory-evolve）' @($rows | Where-Object { $_.Tag -eq '插件捆绑' } | Sort-Object Name)

[System.IO.File]::WriteAllText($ListFile, $sb.ToString(), (New-Object System.Text.UTF8Encoding $false))

# --- 同步到 Obsidian 副本 ---
if (Test-Path $BFile) {
    $a = Get-Item $ListFile; $b = Get-Item $BFile
    if ($b.LastWriteTime -gt $a.LastWriteTime) {
        Copy-Item $BFile $ListFile -Force
        $loser = $ListFile; $winner = $BFile
    } else {
        Copy-Item $ListFile $BFile -Force
        $loser = $BFile; $winner = $ListFile
    }
    $txt = [System.IO.File]::ReadAllText($loser)
    if ($txt -notmatch [regex]::Escape($winner)) {
        try {
            Add-Content -Path $loser -Encoding UTF8 -Value ("- 同步副本：`"{0}`"（按需同步：以修改时间新者覆盖旧者，启用时更新一次即可，无需后台常驻）" -f $winner)
        } catch { Write-Warning "备注追加失败（文件被占用）：$loser" }
    }
}

# --- 差异报告 ---
Write-Output "=== 扫描完成：$nTotal 个 skill（用户级 $nUser / 工作区级 $nWs / 插件捆绑 $nPlug）==="
if ($added.Count -gt 0)   { Write-Output "新增：$($added -join ', ')" }
if ($removed.Count -gt 0) { Write-Output "移除：$($removed -join ', ')" }
if ($changed.Count -gt 0) { Write-Output "更新日期变动：$($changed -join '；')" }
if ($added.Count -eq 0 -and $removed.Count -eq 0 -and $changed.Count -eq 0) { Write-Output '与上一版无变动' }
