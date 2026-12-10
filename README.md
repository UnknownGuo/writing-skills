# 无线信道写作规范 Skills（`writing-skills`）

本仓库收录了作者日常用于科研论文与项目技术报告的写作规范 Agent Skills，按学术论文与项目技术文档两条线拆分维护。

## 创作背景与初衷

- **来源与演化**：这组 Skill 最早是在整理了一批质量较好的历史已发表论文和历史项目技术文档后提取创建的；在随后的实际使用过程中，作者通过不断与 AI 对话、结合逐字手改记录与审稿批注，一遍遍针对细节提出意见并持续修正，才逐步打磨成目前的形态。
- **领域侧重**：整体用词、公式风格、评价指标、信道参数表述以及绘图习惯都明显偏向**无线信道测量与建模**方向，同时也融入了作者本人对学术论文和工程方案文档结构的理解与偏好。
- **欢迎赐教**：这些规范最初服务于个人写作习惯，难免仍有考虑不周或适用范围有限的地方。**非常欢迎同领域师友和课题组同门试用，更欢迎大家多多赐教、指出不足，或一起补充完善！**

---

## 仓库目录说明

仓库内同时维护两个独立的写作 Skill（**不设顶层统一总入口**，避免学术论文规则与项目方案规则混用）：

| Skill 名称 | 子目录 | 适用场景 | 建议挂载路径 |
|---|---|---|---|
| `writing-paper` | `writing-paper/` | 中英文学术期刊论文（IEEE Transactions、Letters 及中文核心期刊）的写、改、审、润色、术语与图表规范 | `~/.claude/skills/writing-paper`<br>`~/.gemini/config/skills/writing-paper`<br>`~/.agents/skills/writing-paper` |
| `writing-proposal` | `writing-proposal/` | 中文项目技术方案与技术分析报告（前期设计报告、申报书、任务书技术章节、外场实测与理论计算/仿真对比报告、指标符合性分析与方案示意图）的写、改、审与绘图规范 | `~/.claude/skills/writing-proposal`<br>`~/.gemini/config/skills/writing-proposal`<br>`~/.agents/skills/writing-proposal` |

目录组成：
- `writing-paper/`：期刊论文 Skill（`SKILL.md`、`论文写作规范.md`、`论文结构模板.md`、`论文术语表.md`，以及指向 `../shared` 的相对软链）
- `writing-proposal/`：项目方案与报告 Skill（`SKILL.md`、`写作规范.md`、`画图规范.md`、`指标符合性模板.md`，以及指向 `../shared` 的相对软链）
- `shared/`：两条线共用的中文术语口径（`术语表.md`）、文字通则（`文字通则.md`：括号、标点、数字与单位）、`.docx` 公式与排版手册（`Word公式与排版.md`）以及修订比对辅助脚本（`工具/`：`读改稿.py`、`uno_accept.py`、`uno_compare.py`、`转写.py`）

---

## 快速接入（Mac / Linux）

将整套仓库克隆到本地固定路径后，把 `writing-paper` 与 `writing-proposal` 软链接到所用 Agent 的 skills 目录即可（仓库内的 `shared -> ../shared` 软链接会同步生效）：

```bash
# 1. 拉取仓库到本地固定位置
git clone https://github.com/UnknownGuo/writing-skills.git ~/Documents/writing-skills

# 2. 创建软链接挂载到对应工具（按实际使用的工具选择）
mkdir -p ~/.gemini/config/skills ~/.claude/skills ~/.agents/skills

# Antigravity
ln -s ~/Documents/writing-skills/writing-paper ~/.gemini/config/skills/writing-paper
ln -s ~/Documents/writing-skills/writing-proposal ~/.gemini/config/skills/writing-proposal

# Claude Code / Codex（按需）
ln -s ~/Documents/writing-skills/writing-paper ~/.claude/skills/writing-paper
ln -s ~/Documents/writing-skills/writing-proposal ~/.claude/skills/writing-proposal
ln -s ~/Documents/writing-skills/writing-paper ~/.agents/skills/writing-paper
ln -s ~/Documents/writing-skills/writing-proposal ~/.agents/skills/writing-proposal
```

> **Windows 提示**：如果本地 Git 未开启符号链接支持，`writing-paper/shared` 与 `writing-proposal/shared` 可能会显示为纯文本链接；可直接将仓库根目录的 `shared/` 文件夹分别复制进两个子目录替换即可。
> **同步更新**：后续仓库规则更新后，在 `~/Documents/writing-skills` 目录运行一次 `git pull` 即自动生效。

---

## 欢迎提出建议或参与协作

- **提出问题或文字建议**：直接在 GitHub 仓库顶部的 **Issues → New issue** 留言，说明哪条规范有歧义、哪些写法在特定期刊/场景下更合适即可。
- **直接修改并共同维护（Pull Request）**：
  1. 点击本页右上角 **Fork**，复刻一份到个人账号；
  2. 修改或补充对应规范文件后提交；
  3. 回到本仓库页面点击 **Pull requests → New pull request** 提交合并申请，感谢赐教！
