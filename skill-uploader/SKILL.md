---
name: skill-uploader
description: 把本机 .dsh\skills\ 下的技能上传到 GitHub 技能库 leo-dsh-skills（https://github.com/Leo79081/leo-dsh-skills.git）并同步各设备。触发词：「上传技能」「同步技能库」「把这个 skill 传到 git」。
---

# 技能上传

把 `.dsh\skills\<id>\` 的技能同步进 GitHub 技能库，其他设备 `git pull` 即可用。

## 仓库信息（已核实 2026-12-16）

- 本地仓库：项目根下 `leo-dsh-skills\`（与 `.dsh\skills\` 平级），分支 `main`
- 远程：`https://github.com/Leo79081/leo-dsh-skills.git`
- 网络：直连被拦时走本机代理 `http://127.0.0.1:7890`（仓库已配 `http.proxy` / `https.proxy`，`http.sslBackend=openssl`；代理没开就连不上，先探端口）
- 认证：沙箱里 Git 凭据管理器弹窗起不来 → **问用户要 fine-grained PAT**（Contents 读写、限本仓库）用环境变量方式推；用户不肯给就给出终端命令让用户自己跑

## 步骤

1. **确认源**：`.dsh\skills\<id>\SKILL.md` 存在，frontmatter 有 `name` + `description`（缺就先补，别上传半成品）
2. **复制**：整个 `<id>\` 文件夹复制进 `leo-dsh-skills\<id>\`（已存在则覆盖，内容以 `.dsh\skills\` 为准）
3. **更新清单**：`leo-dsh-skills\README.md` 技能清单表加一行（技能 / 用途 / 触发词）
4. **提交**：`cd leo-dsh-skills` → `git add -A` → `git commit -m "add skill: <id>"`
5. **推送**：PAT 走环境变量 `git push "https://<PAT>@github.com/Leo79081/leo-dsh-skills.git" main`；无 PAT 就把下面命令给用户：
   ```powershell
   cd "<项目根>\leo-dsh-skills"
   git push origin main
   ```
6. **验证**：`git ls-remote origin` 的 main 与本地提交一致才算成功
7. **收尾**：提醒各设备 `git pull` 同步；提醒用户撤销用过的 PAT

## 自检（判据是远程，不是"我推了"）

- [ ] `git ls-remote` 远程 main = 本地 HEAD
- [ ] README 技能清单表已加该技能一行
- [ ] 技能 frontmatter 完整（name + description + 触发词）
- [ ] 已提醒用户撤销 PAT、各设备 pull

## 纪律

- 场景记忆（`场景\<名>\`）**不进库**，只传技能本体
- 只增不改：库内技能结构不动，新技能一律新增文件夹
- 推送失败先查代理（7890 端口）和 PAT 有效期，别盲目重试
