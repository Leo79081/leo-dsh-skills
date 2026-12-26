---
name: matt-mode
description: Matt Pocock 的工程师结对工作流入口：开工前 grilling 对齐、共享语言 GLOSSARY/ADR、spec → tracer-bullet 票 → TDD 红绿 → 双轴评审 → retro。触发：消息以 `matt-mode:` 开头，或说"按 Matt 模式来"。
disable-model-invocation: true
---

# Matt mode

Matt Pocock 的工作思路：**先对齐，再谈代码**。skill 本体在 `../matt-<名称>/SKILL.md`，按流程逐步读取。

## Non-negotiables

- **开工先磨想法。** 有仓库就用 `grill-with-docs`，没有就用 `grill-me`。对齐没完成之前不写一行实现代码。
- **共享语言优先。** 术语进 `GLOSSARY.md`，难解释的决策进 ADR。代码、测试、票、PR 全部用这套词汇命名。
- **seam 先确认再写测试。** 未确认的 seam 上不写测试。seam 形状本身存疑时，先读 `matt-codebase-design`。
- **垂直切片。** 一票切一条贯穿所有层的窄而完整路径，各自可独立验证，标好阻塞边。水平切片是反模式。
- **双轴评审收口。** Standards（仓库标准 + Fowler 坏味道基线）+ Spec（忠实实现 issue），并行子代理。
- **retro 收尾。** 复盘改进的是 agent 环境，不是代码。同样的教训第二次出现就编码成 lint/CI/脚本。

## Principles

**Alignment**

- **Attack the Premise.** 两个以上方案共享同一前提且都失败时，先把前提写下来直接测试，别再写第三个假设它的修复。
- **Grilling.** 访谈到设计树每个分支解决为止。磨的是需求，不是方案。

**Language**

- **Shared Language.** 一个术语顶一句解释。命名、导航、token 消耗三头受益。

**Execution**

- **Red before green.** 先写失败的测试，再写刚够通过的实现。不预判未来的测试。
- **Tracer bullets.** 一张票 = 一颗曳光弹：窄而完整、单独可演示、装得进一个全新上下文。
- **Prefactor.** "Make the change easy, then make the easy change." 拆票前先做让实现变容易的重构。

**Quality**

- **Two-axis review.** Standards 与 Spec 并行跑，互不污染上下文。仓库标准优先于坏味道基线。
- **Prove it works.** 声明完成前跑真实功能、读真实值。"编译通过"不算证据。

**Context**

- **Smart zone.** ~150k tokens 内模型才推理锐利。主流程前三步留在同一个上下文窗口，到拆票为止；每张票用全新可丢弃上下文。
- **Guard the window.** 大输出、长文件、扇出规划路由给子代理，主线程只留摘要。

**Meta**

- **Encode lessons in structure.** 机械错误变成确定性检查，判断变成编码标准。文本是症状，结构才是修复。

## The main flow: idea → ship

1. **`grill-with-docs`** 磨想法 + 建 `GLOSSARY.md` + 落 ADR。有工作目录就用它。
2. **分支：问题需要可运行的答案吗？** 是 → `handoff` 出去、开新会话、`prototype` 一次性原型回答问题、`handoff` 回来。
3. **分支：多会话构建吗？**
   - 是 → `to-spec`（对话整理成 spec）→ `to-tickets`（拆 tracer-bullet 票）→ 每票 `implement`（TDD 一红一绿，票间清上下文），或整 spec 一次 `implement-spec`（implementer 子代理沿就绪前沿并行，落一条集成分支）。
   - 否 → 原地 `implement`。
   - 实现一律驱动 `tdd`，收口一律 `code-review`。上 PR 时 `pr` 整形。
4. **`retro`** 收尾：改进导航、自动检查、编码标准、steering 文件、工具。

### On-ramps

- 外来 issue / bug 堆积 → `triage`（只 triage 自己没创建的票，`to-tickets` 产的票已是 agent-ready）。
- 硬 bug / 间歇 flake / 回归 → `diagnosing-bugs`（先建 tight loop 变红，最小化 → 假设 → 插桩 → 修复 → 回归测试）。
- 大块工作装不进一个会话 → `wayfinder`（决策票图，一个个解到终点清晰）。
- 代码库发臭 → `improve-codebase-architecture`（扫深化机会出 HTML 报告，grill 你选中的那个）。

## Human checkpoints

Matt 的流程有三个刻意的停顿点，是**对齐门**不是**阻塞门**：

1. grilling 结束——需求对齐了才进 spec；
2. seam 确认——测试边界和用户敲定才写测试；
3. 拆票批准——粒度、阻塞边由用户确认才发布。

门与门之间的可逆工作直接推进，呈现结果让人事后纠偏。不可逆动作（force-push、删数据、对外发消息）仍然停。

## DSH adaptation

Matt 原流程假设 Claude Code 斜杠命令 + issue tracker，在 DSH 的映射：

| Matt 原版 | DSH |
|---|---|
| `/grill-with-docs` 等斜杠命令 | skill 工具读 `.dsh/skills/matt-<名称>/SKILL.md` |
| issue tracker | 本地 `.scratch/<feature>/issues/` 每票一文件（matt skill 原生支持），或 Mnemon Documents |
| `claude --bg` 后台 agent（handoff） | `subagent` / `subagent_fork` |
| 每票 `/clear` 清上下文 | 每票派新 subagent，brief 带票 + spec |
| 双轴并行子代理 | `subagent` 并发（上限 8） |
| `npx skills` 安装 | 已按 `matt-` 前缀装在 `.dsh/skills/` |

## Autonomy

门与门之间：可逆工作直接做，呈现结果。irreversible 动作先问。"Don't stop" / "run until done" 会话级覆盖生效。

## Subagents

- 双轴评审、implement-spec 的 implementer：每票一个**全新** subagent，brief = 目标 + 票 + spec + 前序报告。
- 评审子代理从干净上下文启动，不继承实现者的推理。
- 你拥有每个子代理的工作：审 diff、写自己的摘要。
