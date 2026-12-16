---
name: skill-uploader
description: 把本机 .dsh\skills\ 下所有技能按最新版本全量同步到 GitHub 技能库 leo-dsh-skills（https://github.com/Leo79081/leo-dsh-skills.git），新增/改动/删除都同步，README 清单跟着目录走。触发词：「上传技能」「同步技能库」「把这个 skill 传到 git」「同步所有技能」。
---

# 技能全量同步

把 `.dsh\skills\` 整体镜像进 GitHub 技能库——**最新版本为准**，其他设备 `git pull` 即可用。

## 仓库信息（已核实 2026-12-16）

- 本地仓库：项目根下 `leo-dsh-skills\`（与 `.dsh\skills\` 平级），分支 `main`
- 远程：`https://github.com/Leo79081/leo-dsh-skills.git`
- 网络：直连被拦时走本机代理 `http://127.0.0.1:7890`（仓库已配 `http.proxy` / `https.proxy`，`http.sslBackend=openssl`；代理没开就连不上，先探端口）
- 认证：沙箱里 Git 凭据管理器弹窗起不来 → **问用户要 fine-grained PAT**（Contents 读写、限本仓库）用环境变量方式推；用户不肯给就给出终端命令让用户自己跑

## 步骤

1. **盘点**：列出 `.dsh\skills\` 下所有技能文件夹，与 `leo-dsh-skills\` 现有内容对比，分三类——新增（库内没有）、改动（内容不同）、删除（库内有但 `.dsh\skills\` 已没有）
2. **同步内容**（以 `.dsh\skills\` 为准，最新版本覆盖库内旧版）：
   - 新增/改动：整个 `<id>\` 文件夹复制进 `leo-dsh-skills\<id>\`
   - 删除：`git rm -r leo-dsh-skills\<id>\`（删之前跟用户确认一句，别静默丢技能）
   - 每个技能的 SKILL.md frontmatter 必须有 `name` + `description`，缺的先补再传
3. **更新清单**：`leo-dsh-skills\README.md` 技能清单表改成与 `.dsh\skills\` 目录完全一致（技能 / 场景或用途 / 触发词），安装说明里的文件夹列表也同步
4. **提交**：`cd leo-dsh-skills` → `git add -A` → `git commit -m "sync skills: <一句话摘要，如 add: foo; update: bar; remove: baz>"`
5. **推送**：PAT 走环境变量 `git push "https://<PAT>@github.com/Leo79081/leo-dsh-skills.git" main`；无 PAT 就把下面命令给用户：
   ```powershell
   cd "<项目根>\leo-dsh-skills"
   git push origin main
   ```
6. **验证**：`git ls-remote origin` 的 main 与本地提交一致才算成功
7. **收尾**：提醒各设备 `git pull` 同步；提醒用户撤销用过的 PAT

## 自检（判据是远程，不是"我推了"）

- [ ] `git ls-remote` 远程 main = 本地 HEAD
- [ ] README 技能清单表与 `.dsh\skills\` 目录逐项一致（数量 + 名称）
- [ ] 每个技能 frontmatter 完整（name + description + 触发词）
- [ ] 删除类操作已跟用户确认
- [ ] 已提醒用户撤销 PAT、各设备 pull

## 纪律

- 场景记忆（`场景\<名>\`）**不进库**，只传技能本体
- **镜像同步**：`.dsh\skills\` 是唯一事实源，库内永远跟它一致；改动覆盖旧版，删除跟着删
- 推送失败先查代理（7890 端口）和 PAT 有效期，别盲目重试
