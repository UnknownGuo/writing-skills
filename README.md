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
| `writing-proposal` | `writing-proposal/` | 中文项目技术方案与技术分析报告（前期设计报告、申报书、任务书技术章节、外场实测与仿真对比报告、指标符合性分析与方案示意图）的写、改、审与绘图规范 | `~/.claude/skills/writing-proposal`<br>`~/.gemini/config/skills/writing-proposal`<br>`~/.agents/skills/writing-proposal` |

## 按任务选读

两个入口都链接到所需规则。先看交付物，再按当前小节或检查目标选读。保留原有文件名，旧章节迁移位置见各文件开头的索引。

- [论文入口](writing-paper/SKILL.md)按题目与摘要、引言、方法、结果、图表、引文和语言等任务分流。[论文结构模板](writing-paper/论文结构模板.md)保留全文骨架，[论文写作规范](writing-paper/论文写作规范.md)保留中文、通用行文和符号规则。
- [方案入口](writing-proposal/SKILL.md)分开处理资料改编、结果分析和从零起草。[写作规范](writing-proposal/写作规范.md)负责结构与方法，[正文与格式](writing-proposal/references/正文与格式.md)负责润色和排版。指标判定、实测对比和画图各有专用文件。
- 两个目录的 `shared` 都指向仓库的 [shared](shared/)，共用术语、符号、排印、证据核对与工具。各自的 `examples/` 存放可公开的示范句，示例数值不作为稿件事实。
- [蒸馏与复核](shared/蒸馏与复核.md)仅用于维护。单次观察、未发表稿件、批注和真实评测材料留在本地。`archive/`、`版本记录.md`、`evals/` 和 `local_evals/` 不随仓库发布。

## 只读检查和回归

在仓库根目录运行，路径换成实际文件。检查器使用 Python 3.9 及以上版本的标准库，支持多个 UTF-8 文本文件或 Word 文件。

```bash
python3 shared/工具/lint_writing.py --mode paper main.tex sections/results.tex
python3 shared/工具/lint_writing.py --mode proposal --json 方案.md 报告.docx
python3 -m unittest discover -s tests -v
```

- `format` 标出单位间距、标点、拼写等格式疑点。`review` 提醒核对乘号、术语、句尾表达或达标依据。保留作者的 `×` 偏好，检查器不改稿、不统计所谓 AI 率。退出码 0 表示无格式项，1 表示有格式项待复核，2 表示参数或文件错误。
- `.tex` 和 `.md` 按文件行号定位，跳过常见公式、注释及代码区域。仅扫描传入文件，不展开宏或追踪子文件。可用行尾 `% lint-ignore: unit-space` 或 `<!-- lint-ignore: multiply -->` 忽略当行指定规则。多个规则名用逗号分隔。`.txt` 按普通文本扫描。
- `.docx` 读取正文和表格中的文字，按 XML 段落顺序定位，跳过删除文字和 OMML 公式。页眉、页脚、图中内容、字形和实际页码需另查。核对批注可用 `python3 shared/工具/读改稿.py 批注版.docx 上一版.docx`，依赖 `python-docx`，上一版可省略。
- 单元测试使用合成样例，另检查资源链接和每份规则文档的 12 KiB 维护预算。选读测试用 `python3 tests/check_routes.py` 生成不带答案的题目，交给只能看到入口和题目的独立会话。将其 JSON 数组存入临时文件后运行 `python3 tests/check_routes.py 答案.json`。这项测试只评估技能和首选参考文件的选择。
- 比较版本时，用同一份未参与修订的试稿和同一任务分别执行，独立核对修改范围、数字与引文、主张和必要条件。单独记录未能判断的项目。语言质量需要审读实际改稿，不能由检查器命中数推断。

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
> **同步更新**：后续仓库规则更新后，在 `~/Documents/writing-skills` 目录运行一次 `git pull` 即自动生效；重要论文/报告交付期间请先看下面的“版本锁定建议”。

---

## 版本锁定建议（重要论文/报告交付期间）

- **交付期间不要更新挂载目录**：重要论文或项目报告进入统稿、送审或交付阶段后，不要在挂载目录（如 `~/Documents/writing-skills`）直接 `git pull`，避免写作过程中规则漂移。
- **把挂载指向固定版本的独立 worktree**：需要同时保留旧版规范时，用 tag 或 commit SHA 建一个独立 worktree，把 skill 软链指向它，完稿后再切回主目录：
  ```bash
  git worktree add ../writing-skills-v0.25 <tag-or-sha>
  ln -sfn /absolute/path/to/writing-skills-v0.25/writing-paper ~/.claude/skills/writing-paper
  ln -sfn /absolute/path/to/writing-skills-v0.25/writing-proposal ~/.claude/skills/writing-proposal
  ```
- **切换前检查**：确认旧挂载目录没有未提交改动；切换后分别在论文和方案任务里做一次最小读取测试，确认 `shared/` 软链仍能访问。
- **完稿后再同步**：把挂载切回主目录，按正常流程更新；不要在交付文件中留下指向临时 worktree 的绝对路径。

---

## 欢迎提出建议或参与协作

- **提出问题或文字建议**：直接在 GitHub 仓库顶部的 **Issues → New issue** 留言，说明哪条规范有歧义、哪些写法在特定期刊/场景下更合适即可。
- **直接修改并共同维护（Pull Request）**：
  1. 点击本页右上角 **Fork**，复刻一份到个人账号；
  2. 修改或补充对应规范文件后提交；
  3. 回到本仓库页面点击 **Pull requests → New pull request** 提交合并申请，感谢赐教！
