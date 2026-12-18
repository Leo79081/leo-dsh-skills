# LEO DSH Skills

DSH（DeepSeek Harness）技能库：LEO 工作台（淋雨家记忆架构 · DSH 单项目版）的场景技能集合。

## 技能清单

| 技能 | 场景 | 触发词 |
|---|---|---|
| `intel` | 市场情报 | 「市场情报」 |
| `leo-build-scene-memory` | 建场景 | 「建场景」「给XX场景建记忆」 |
| `leo-skill-uploader` | 技能上传 | 「上传技能」「同步技能库」「把这个 skill 传到 git」 |

## 安装（其他设备拉取）

1. `git clone <仓库地址>`
2. 把仓库里的技能文件夹复制到 DSH 项目根目录的 `.dsh\skills\` 下：
   - `intel\SKILL.md` → `.dsh\skills\intel\SKILL.md`
   - `leo-build-scene-memory\SKILL.md` → `.dsh\skills\leo-build-scene-memory\SKILL.md`
   - `leo-skill-uploader\SKILL.md` → `.dsh\skills\leo-skill-uploader\SKILL.md`
3. 新开会话即自动加载技能。

## 说明

- 技能引用的场景记忆（`场景\<场景名>\场景私有记忆.md`、定位卡）是各工作台本机的数据，不在本库内。
- 新场景用 `leo-build-scene-memory` 技能一键生成四件套（技能 + 定位卡 + 私有记忆骨架 + AGENTS.md 索引行）。
