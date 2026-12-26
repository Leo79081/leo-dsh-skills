# pstack-poteto-mode · DSH 适配层

> 本文件是 `SKILL.md`（Cursor 原版 verbatim 移植）的 DSH 运行适配件。入口被触发时与 SKILL.md 一起读取。
> 原移植保持纯净不改；所有 Cursor 专有引用在此逐条映射为 DSH 原生机制。
> 环境实测：DSH 0.3.0-rc.2 · 子代理模型仅 teleai/Xing4.1-Preview · workspace `F:\同步文件夹\DAHEI agent 架构 20261214`

---

## 1. 调用方式差异

| Cursor | DSH |
|---|---|
| 用户敲 `/poteto-mode`，技能自动进入上下文 | 技能 frontmatter 带 `disable-model-invocation: true`，模型不能自动加载。触发约定：用户消息以 `poteto-mode:` 开头（或说"按土豆姐模式来"）→ agent 直接 `read` 本目录 `SKILL.md`，等效加载 |
| 技能目录自动发现 | DSH filesystem skill 提供者监视 `.dsh/skills/`，本 skill 及其 22 套 playbooks 已就位 |

## 2. 工具映射（SKILL.md 中每个 Cursor 引用）

| SKILL.md 原引用 | DSH 原生替代 | 说明 |
|---|---|---|
| `Task` 工具 spawn 子代理 | `subagent` / `subagent_fork` | 独立上下文，只回结论；并发上限 8 |
| `subagent_type: "poteto-agent"` | 角色用 prompt 区分 | 在子代理任务里写明"你是 poteto-agent：先读 `<本目录绝对路径>/worker.md`"（SKILL.md 第 20 行的 kickoff 规则保留，以文件路径代替类型名） |
| `todolist` 工具 | `todo_write` | playbook 步骤先落任务清单 |
| `~/.cursor/rules/pstack-models.mdc` 角色模型 | 适配层 §3 | 单模型环境：角色差异用 reasoning effort + prompt 角色扮演；多模型授权后可直接映射回逐行配置 |
| `/loop` 唤醒机制 | `create_goal` | 持久目标 + 自动续跑轮次；blocked 状态 = 逃生口（连续 3 轮同一阻塞条件） |
| `run_in_background: true` | `subagent` 默认即后台委派 | 委派后不阻塞主会话 |
| `cursor-team-kit` 的 `/deslop` | `pstack-unslop` skill（本移植自带） | 提交前文本去 AI 味 |
| `cursor-team-kit` 的 `control-ui` / `control-cli` | pwsh 自建验证脚本 | 跑真实应用/命令取证；证据落盘文件 |
| "Project worker"（Cursor Projects 概念） | DSH 无此概念，并行统一走 `subagent` | bot 协调者派发模式 → 适配层 §4 |
| `agent mode (readonly strips MCP)` | subagent 自带独立工具面 | 以 subagent 的实际工具为准 |

## 3. 角色模型配置（替代 pstack-models.mdc）

本 profile 仅授权单一模型家族（teleai/Xing4.1-Preview），无法按 SKILL.md 的多模型面板（Opus/Fable/Gemini 各异）配置。替代规则：

- **代码 / 散文 / 判断**：主会话模型直接执行
- **平凡机械编辑**：主会话模型 + 简短 prompt（无需降档，单模型环境无 cheaper tier）
- **评审面板 / 设计竞标（arena）**：角色分离 —— 同一模型用不同 system prompt 扮演 builder / reviewer / red-team；**人工抽检 transcript 补跨家族盲评的缺口**
- **推理预算差异**：需要时用 subagent 的 provider/model/reasoning_effort 参数区分角色强度（仅当 profile 有多模型授权时生效）
- 若 profile 未来增加第二个模型家族：SKILL.md 的逐行配置语义直接可用（每角色一行），arena 恢复真跨家族评审

## 4. Bot 协调者派发模式（她的 Grok Bot 场景）

她的"bot 当协调者、派发云端 agent"在 DSH 的等价物：

```
主会话（保持上下文干净）
  └─ subagent: "你是 poteto-agent。先读 <worker.md 绝对路径>。
                目标 <goal>。用 /poteto-mode 式五要素自路由。
                验证用 pwsh 跑真实命令，证据落盘。"
```

bot 常驻化（她的 routines）→ `schedule_create` 定时任务投递到本会话 + subagent 执行。

## 5. Playbook 与原则的读取路径

- Playbooks：`<本目录>/playbooks/<title>.md`（22 套，kebab-case 文件名见 SKILL.md 末尾清单）
- 原则叶子：`../pstack-principle-<title>/SKILL.md`（24 条）；SKILL.md 的 Principles 段已内联索引，汇报时点名所用原则
- worker.md：`<本目录>/worker.md`（子代理开工必读第一行）

## 6. 通宵契约的 DSH 落法

```
create_goal:
  objective: <五要素合并>
  完成条件: done means <可判定谓词>（写进 objective）
  决策日志: workspace/decisions.tsv（show-me-your-work 的 tsv 模板）
  权限: 可逆操作直接推进（never block on the human）
  逃生口: 同一阻塞连续 3 轮 → action=blocked + blocked_reason
  晨间: /show-me-your-work 复核 + /ketchup 快览
```

## 7. 不变项（DSH 与 Cursor 语义一致，直接照用）

- 五要素 prompt 纪律（不写 how、不写故障猜想）
- 首条消息先复述目标与最小改动
- "No is an acceptable answer"——拒绝谄媚，真实判断
- 不可逆操作必停（force-push、deploy、数据删除、对外消息）
- 会话覆盖："don't stop" / "going to bed" / "run until done" → 持续推进
- PR 标题 `type(scope): subject`、PR body 六段式（Why / What changed / Scope / Tradeoffs / Blast Radius / Verification）
