# 写作蒸馏仓库（双 Skill 同仓维护）

本目录同时维护两个独立的 Agent 写作技能（**不设顶层 `writing` 自动触发总入口**，避免两条线规则混用）：

| Skill 名称 | 子目录 | 适用场景 | 全局挂载路径 |
|---|---|---|---|
| `writing-paper` | `writing-paper/` | 中英文学术期刊论文（IEEE Transactions、Letters 及中文核心期刊）的写、改、审、润色、术语与图表规范 | `~/.claude/skills/writing-paper`<br>`~/.gemini/config/skills/writing-paper`<br>`~/.agents/skills/writing-paper` |
| `writing-proposal` | `writing-proposal/` | 中文项目技术方案与分析报告（前期设计报告、申报书、任务书技术章节、外场实测与仿真对比报告、指标符合性分析与方案示意图）的写、改、审与绘图规范 | `~/.claude/skills/writing-proposal`<br>`~/.gemini/config/skills/writing-proposal`<br>`~/.agents/skills/writing-proposal` |

## 仓库目录结构

- `writing-paper/`：期刊论文 Skill（含 `SKILL.md`、`论文写作规范.md`、`论文结构模板.md`、`论文术语表.md`，及指向 `../shared` 的软链）
- `writing-proposal/`：项目技术方案 Skill（含 `SKILL.md`、`写作规范.md`、`画图规范.md`、`指标符合性模板.md`，及指向 `../shared` 的软链）
- `shared/`：两条线共用的底层排版与辅助脚本（不单独拆为第三个 Skill）：
  - `Word公式与排版.md`：程序生成/修改 `.docx` 时的 OMML 公式、LibreOffice/Word 兼容与排版核验流程
  - `工具/`：`读改稿.py`、`uno_accept.py`、`uno_compare.py`、`转写.py`
- `archive/`：历史证据与未确认观察存档（**日常写稿、改稿、审稿均不加载**）：
  - `观察备忘.md`：尚未确认为通用规则的单次观察（严禁据此改动正文）
  - `改稿实例.md`：早期技术方案逐句改稿原文对照备查
  - `论文文献清单.md`：21 篇课题组论文代号索引备查
  - `录音或其他记录/`：历史项目统稿录音与逐字稿归档（新项目录音请直接存入对应项目目录）
- `版本记录.md`：本仓库规则演进日志
