---
name: leo-skill-uploader
description: 把本机 .dsh\skills\ 与 GitHub 技能库 leo-dsh-skills（https://github.com/Leo79081/leo-dsh-skills.git）双向同步：两边技能不一样时按最新版本对齐（本地新的推库、库新的拉本地），保证所有设备技能一致。触发词：「同步技能库」「上传技能」「把这个 skill 传到 git」「同步所有技能」。
---

# 技能双向同步

让 `.dsh\skills\`（本机）和 GitHub 库保持一致，所有设备 `pull` 后技能就是最新版。**GitHub 库是中枢，本机是编辑点。**

## 仓库信息（已核实 2026-12-16）

- 本地仓库：项目根下 `leo-dsh-skills\`（与 `.dsh\skills\` 平级），分支 `main`
- 远程：`https://github.com/Leo79081/leo-dsh-skills.git`
- 网络：直连被拦时走本机代理 `http://127.0.0.1:7890`（仓库已配 `http.proxy` / `https.proxy`，`http.sslBackend=openssl`；代理没开就连不上，先探端口）
- 认证：沙箱里 Git 凭据管理器弹窗起不来 → **问用户要 fine-grained PAT**（Contents 读写、限本仓库）用环境变量方式推；用户不肯给就给出终端命令让用户自己跑

## 步骤

1. **拉库**：`cd leo-dsh-skills` → `git fetch origin` → `git checkout main` → `git pull origin main`（先拿到库的最新状态再比，别拿旧状态误判）
2. **盘点比对**：列出 `.dsh\skills\` 和 `leo-dsh-skills\` 两个目录下的技能，分四类：
   - **一致**：内容哈希相同 → 跳过
   - **本地新**：库里有但内容不同，且本地文件修改时间晚于库内该技能的最近提交时间 → 本地覆盖库（复制进 `leo-dsh-skills\<id>\`）
   - **库新**：库里有但内容不同，且库内提交时间晚于本地文件修改时间 → 库覆盖本地（复制进 `.dsh\skills\<id>\`）
   - **冲突**：两边自上次同步后都改过（时间戳都新）→ **问用户留哪个**，别自己猜
   - **单边独有**：本地有库没有 → 推库；库有本地没有 → 拉本地（拉之前跟用户确认一句，别静默多装技能）
3. **校验 frontmatter**：每个技能的 SKILL.md 有 `name` + `description`，缺的先补再同步
4. **更新清单**：`leo-dsh-skills\README.md` 技能清单表改成与实际目录一致（技能 / 场景或用途 / 触发词），安装说明里的文件夹列表同步
5. **提交推送**：`git add -A` → `git commit -m "sync skills: <一句话摘要，如 pull: foo; push: bar>")` → PAT 走环境变量 `git push "https://<PAT>@github.com/Leo79081/leo-dsh-skills.git" main`；无 PAT 就把下面命令给用户：
   ```powershell
   cd "<项目根>\leo-dsh-skills"
   git push origin main
   ```
6. **验证**：`git ls-remote origin` 的 main 与本地 HEAD 一致才算成功；本地 `.dsh\skills\` 与 `leo-dsh-skills\` 内容哈希全部一致
7. **收尾**：提醒各设备 `git pull` 同步；提醒用户撤销用过的 PAT

## 自检（判据是两边一致，不是"我推了"）

- [ ] `git ls-remote` 远程 main = 本地 HEAD
- [ ] `.dsh\skills\` 与 `leo-dsh-skills\` 逐技能内容哈希一致
- [ ] README 技能清单表与实际目录逐项一致
- [ ] 冲突项已问用户；单边独有拉取已确认
- [ ] 已提醒用户撤销 PAT、各设备 pull

## 纪律

- 场景记忆（`场景\<名>\`）**不进库**，只同步技能本体
- 时间戳判定「最新」：本地看文件修改时间，库看该技能最近提交的提交时间；拿不准就问
- 推送失败先查代理（7890 端口）和 PAT 有效期，别盲目重试
- 所有设备跑完同步后技能内容必须一致——这是判据
