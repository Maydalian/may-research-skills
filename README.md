# May Research Skills

15 个个人科研常用技能，按 5 个功能模块查找，每个技能可独立下载安装。封装版本：**Version V3**。

这是整理与定制集合，保留各组件的原作者、版本与许可，不代表全部原创。适用于能读取 `SKILL.md` 的 AI 客户端；安装与实际执行是两回事，桌面软件和网络工具需要在新设备配置。

**先看：[另一台电脑安装指南](docs/INSTALL.md) · [平台与依赖](docs/COMPATIBILITY.md) · [GitHub 页面中文说明](docs/GITHUB.md) · [来源与许可](LICENSE.md)**

## 主任专属讲课PPT

新加入 **Director Academic Lecture（技能Version V2）**。默认使用已保留的43页《排版模板.pptx》，输入ChatGPT思路和Codex文献调研支持，病例可选；保存从内容思路、图文比例、真实文献图、逐章审核到可编辑转换的十类规则。

- [使用说明](docs/DIRECTOR_ACADEMIC_LECTURE.md)
- [下载单独技能包](https://github.com/Maydalian/may-research-skills/releases/download/V3/artifact-template-director-academic-lecture_V2.zip)
- [下载完整15技能包](https://github.com/Maydalian/may-research-skills/releases/download/V3/may-research-skills_V3.zip)
- [Version V3发布与校验清单](https://github.com/Maydalian/may-research-skills/releases/tag/V3)

原Version V2发布保留；其14技能包不含新加入的主任讲课技能。

## 快速安装

下载本仓库 ZIP 并解压，进入包含 `install.py` 的文件夹，在终端执行：

```powershell
# Windows：查看清单
py -3 install.py --list
# 示例：只安装文献检索技能到 Codex
py -3 install.py --client codex --skill literature-review
```

macOS / Linux 将命令开头的 `py -3` 换成 `python3`。需要 Python 3.10 或更新版本。
Claude Code 将 `--client codex` 换成 `--client claude-code`。其他客户端请使用安装指南的手动复制方式或 `--dest`。

默认不安装任何技能；需明确指定 `--skill`、`--module` 或 `--all`。同名技能已存在时停止，`--update` 会先保留 V 编号备份。安装器不下载依赖、不访问网络、不设置密钥。

## 按功能找到技能

### 文献检索与证据核查

| 技能 | 用途 |
|---|---|
| [literature-review](skills/literature-review/SKILL.md) | 问题或主题 → 可核查的检索与综合结论 |
| [research-paper-close-reading-html](skills/research-paper-close-reading-html/SKILL.md) | 论文与补充材料 → 中文精读HTML、原图及本地问答窗口 |
| [nature-ref-verifier](skills/nature-ref-verifier/SKILL.md) | 参考文献表或DOI → 多源核验与字段差异报告 |

### 实验数据分析

| 技能 | 用途 |
|---|---|
| [qpcr-analysis](skills/qpcr-analysis/SKILL.md) | Ct/Cq或相对表达表 → 先审计和审批方案，再分析、PNG与报告 |
| [western-blot-analysis](skills/western-blot-analysis/SKILL.md) | 条带与曝光序列 → 审计、定量、PNG及结果报告 |

### 科研绘图与组图

| 技能 | 用途 |
|---|---|
| [final-advanced-volcano-plot](skills/final-advanced-volcano-plot/SKILL.md) | 含log2FC、P值、BH-FDR的Excel → 固定风格火山图 |
| [method-explainer-diagram](skills/method-explainer-diagram/SKILL.md) | 已有方法材料 → 方法解释与操作流程图 |
| [nature-figure](skills/nature-figure/SKILL.md) | 数据、图件任务或明确生图需求 → Python/R图件或AI示意草稿 |
| [cell-lct](skills/cell-lct/SKILL.md) | 科学内容或参照图 → 当前Illustrator文档的可编辑矢量图 |
| [scientific-figure-illustrator](skills/scientific-figure-illustrator/SKILL.md) | 真实图源与批准布局 → Illustrator可编辑AI与匹配TIFF |

### 论文写作与汇报

| 技能 | 用途 |
|---|---|
| [nature-polishing](skills/nature-polishing/SKILL.md) | 已有中英文稿 → 英文润色、对照报告；或LaTeX排版修正 |
| [template-to-wps-pptx](skills/template-to-wps-pptx/SKILL.md) | 既有PPT模板与大纲 → WPS演示稿、渲染与版式检查 |
| [Director Academic Lecture — 主任专属讲课PPT](skills/artifact-template-director-academic-lecture/SKILL.md) | ChatGPT思路＋Codex文献调研＋内置43页通用模板 → 可编辑PPT及按需讲稿 |

### 项目结构与文件管理

| 技能 | 用途 |
|---|---|
| [general-research-project-structure](skills/general-research-project-structure/SKILL.md) | 科研目录 → Input/Output、来源追溯与PROJECT_PROGRESS |
| [temporary-multifunction-workspace](skills/temporary-multifunction-workspace/SKILL.md) | 混合任务目录 → Input/Output归档、映射、索引与进度 |

## 文件怎么放

```text
may-research-skills/
  README.md          首页与技能导航
  install.py         跨平台本地安装器
  catalog.json       15 个技能与功能模块
  docs/              安装、平台与 GitHub 使用说明
  skills/
    literature-review/
      SKILL.md       技能入口
      kernel.py      支持代码
    nature-polishing/
      SKILL.md
      references/    已内置所需的共享参考
      assets/        通用写作报告模板
    ...
```

复制技能时保留完整文件夹。`nature-polishing` 已内置所需 `nature-shared` 参考，不需要额外安装共享参考技能。

Windows 安装器与文件结构已本地测试；macOS/Linux 尚未真机验证。WPS/Illustrator 自动操作不承诺在三平台通用，详见兼容性表。不要把示例图或示例数值当成自己的实验结果。
