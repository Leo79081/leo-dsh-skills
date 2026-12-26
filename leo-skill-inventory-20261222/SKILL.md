---
name: leo-skill-inventory-20261222
description: 扫描本机全部 skill（用户级 C:\Users\Jerry Smith\.dsh\skills\ + 各工作区 .dsh\skills\ + 插件捆绑 dsh-memory-evolve）并生成本机Skill清单.md（三列：名字 / 使用场景简介 / 更新日期），同步到 Obsidian 副本并报告变动。触发词：「更新skill清单」「扫描skill」「skill清单」「列出skill」。
---

# Skill 清单扫描

## 用法（一条命令）

运行本技能目录下的 `scan.ps1`：

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<本技能目录>\scan.ps1"
```

脚本自动完成四件事：

1. 扫描三个来源的全部 skill，提取名字、描述、SKILL.md 目录修改日期
2. 重写 `本机Skill清单.md`（工作区根下，三列表格，按来源分节）
3. 同步到 Obsidian 副本（按修改时间取新者覆盖，并补齐对方路径备注）
4. 打印与旧版的差异（新增 / 移除 / 更新日期变动的 skill）

执行后向用户报告差异摘要。

## 扫描源

- 用户级：`C:\Users\Jerry Smith\.dsh\skills\`（全机所有工作区共享）
- 工作区级：工作区根下各 `.dsh\skills\`（自动发现同级全部工作区）
- 插件捆绑：`C:\Users\Jerry Smith\.dsh\profiles\desktop\node_modules\dsh-memory-evolve\skills\`

## 输出格式

- 表头三列：名字 | 使用场景简介 | 更新日期（= SKILL.md 目录最后修改日期，精确到分钟）
- 用户级按前缀分组：dt-* 东泰业务、leo-* LEO 工作台、matt-*、pstack-*、ob-* Obsidian
- 工作区级按来源工作区分小节；同一 skill 用户级+工作区级都装时，工作区级行备注「用户级亦有一份同名」
- 头部注明生成时间、各来源数量、Obsidian 同步副本路径与按需同步规则

## 关键坑（必读）

- `scan.ps1` 必须保存为带 BOM 的 UTF-8。PowerShell 5.1 按 ANSI 读取无 BOM 文件，中文路径会乱码，脚本静默失效
- 无 SKILL.md 的空目录跳过，不进清单
- 同步规则：以修改时间新者覆盖旧者；覆盖后给被覆盖方补「同步副本」备注
- 工作区根 = 脚本目录向上三级（`.dsh\skills\skill-inventory` → 工作区根），输出文件与同步副本路径由此推导，勿硬编码
