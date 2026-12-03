---
name: temporary-multifunction-workspace
description: Organize and maintain a temporary, multi-topic everyday workspace for literature research, statistics, documents, presentations, and miscellaneous tasks. Separate original Input from generated Output, standardize topic/batch/role folders, repair moved references, and maintain a workspace index and progress log. Use for 临时多功能文件夹架构、日常调研和统计文件夹、混合任务工作区整理; do not impose this layout on an established manuscript, figure-module, software, or single-cell pipeline project.
---

# 临时多功能文件夹架构

管理一个长期积累、随时增加任务的日常工作区。一个主题可以是一次调研、一个统计任务、一份PPT，也可以包含若干批次。目录管理不替代具体统计、检索、绘图技能，不重新运行科学分析来验证搬家。

## 架构

```text
<workspace>/
  Input/<主题>/[<子任务或批次>/]原始文件
  Output/<主题>/[<子任务或批次>/]<用途目录>/生成文件
  PROJECT_STRUCTURE.md     # 稳定的目录规则、登记表位置和例外
  PROJECT_PROGRESS.md      # 当前摘要、成果、未完成事项、追加日志
```

根目录只放这两个数据区及有实际用途的控制文件；保留 `.git`、`.codex`、`.agents` 等内部目录。只有出现文件时才创建用途目录。

| 用途目录 | 内容 |
|---|---|
| Reports | HTML、Markdown、报告PDF、说明TXT；旧报告放 Reports/History |
| Scripts | 本任务编写的 Python、R、PowerShell 等代码 |
| Tables | 汇总表、统计表、CSV、Excel；用于阅读/交付的表 |
| SourceData | 清洗、转录、标准化、绘图用的衍生数据；示例数据放 Examples |
| Figures | 图件、绘图候选和版本；图片格式不等于图件用途 |
| Presentations / Manuscript / Videos / Prompts | 演示稿、文稿、视频、提示词 |
| References | 本任务检索获得的论文、网页、补充材料和来源记录 |
| Assets | 报告或演示稿依赖的图片、CSS、JS和提取媒体 |
| QA / Previews | 检查证据与截图 / 供阅读或审核的预览 |
| Json / Logs | 结构化元数据 / 运行日志 |
| Results / Process | 分析工具的成套结果 / 需要保持关联的中间过程 |
| Environment / Cache | 可选运行环境 / 可再生成缓存；不作为交付成果 |
| Packages | ZIP等交付包 |
| History / Final | 完整历史快照 / 已明确确认的当前交付集合 |

按语义分类；报告PDF留在 Reports，统计CSV可以是 Tables，绘图CSV可以是 SourceData，检查PNG属于 QA。References、Environment、Cache、Assets、Process及工具生成的成套 Results 内部可保留原生结构，不对第三方目录逐文件强制分类。

## 操作流程

1. **先恢复上下文。** 阅读项目已有规则、PROJECT_STRUCTURE.md 和 PROJECT_PROGRESS.md；盘点全部主题、实际文件与引用。区分真正的子任务和用途目录，记录大小写、别名、日期、散落文件、空目录、错误分类和失效链接。现有更具体的项目规范优先；本技能只管理被指定的临时工作区。
2. **给出具体归一规则。** 先说明实际发现和目标结构。用户已要求整理时，说明后继续执行。创建逐文件的迁移表，禁止覆盖或把不明归属文件当垃圾。批次目录用 `YYYY-MM-DD`；保留原始文件名及内部标签，避免将科学标签/稿件题名按日期正则乱改。
3. **保护来源和证据。** Input内容不编辑；必要时仅重命名或移动目录并验证每个文件SHA256。不凭名称猜测缺失原始文件，不复制大文件凑齐输入输出；一对多、共享输入、网络调研无本地输入均可显式登记，不创建虚假的配对空目录。
4. **先修依赖再验收。** 迁移计划必须包含受影响的脚本路径、HTML/Markdown链接、CSS/JS资源、JSON当前指针和索引。识别脚本动态拼接路径、`__file__.parents`、R相对路径和PowerShell根深度；不对整个仓库进行裸字符串全局替换。旧审计哈希和当时路径属于历史证据，保持原样并用迁移表追溯。详见 [references/migration.md](references/migration.md)。
5. **维护入口。** 登记表放 `Output/<管理主题>/Json/workspace_index.json`；记录稳定主题ID、实际输入/输出路径、别名、入口、状态及跨主题来源。管理主题名称可由用户选择。PROJECT_STRUCTURE.md 指向登记表和例外；PROJECT_PROGRESS.md 顶部反映当前状态、中间列成果和未完成事项、底部追加本次记录，禁止重写旧日志。
6. **验证交付。** 文件数量与迁移映射一致；Input和所有未编辑文件哈希一致；所有编辑文件有原字节备份；大小写在Windows实际生效；移动后的代码可解析；当前本地入口链接可解析；旧失效链接与新引入问题分别统计。没有运行浏览器或科学分析时不得声称通过这些检查。只有空目录可以直接清理，且须在工作区边界内；不清除非空缓存或旧版本。

## 命名和版本

- 用途目录统一使用上表的大小写，例如 `Scripts`、`Figures`、`QA`、`SourceData`、`Final`。
- 同一主题/子任务优先同名配对；存在多个来源或名称有意不同，登记实际映射和理由即可，不要求所有Output都有同名Input。
- 常见结构为 `Output/<主题>/<日期或子任务>/Reports`。若一个任务只需少量结果，直接 `Output/<主题>/Reports` 即可。
- 新版本推荐 `YYYY-MM-DD_说明_v2`。已有历史文件名和版本标签可保留，不把 `final` 字样自动解释为用户批准。
- Final只收当前确认集合，旧已批准集合继续保存在历史位置；其他任务无需Final。首次整理不推断批准状态，不自动导出TIFF/PDF或改变统计方法。
- 不按论文 Figure N 架构重建日常文件夹，也不强制每主题再创建一套 input/output。

## 可移植工具

本技能完全自包含：Python 3.10+标准库，无绝对个人路径、联网依赖、插件、模型API或管理员要求。Windows/macOS/Linux均使用 `pathlib`；Windows可用 `py -3` 代替 `python`。技能只组织文件，不安装R/Python统计环境，也不把原工作区的数据或浏览器配置打进分享包。

```text
python <skill>/scripts/workspace.py init --root <workspace> --name <名称>
python <skill>/scripts/workspace.py audit --root <workspace> --json <audit.json>
python <skill>/scripts/workspace.py migrate --root <workspace> --plan <plan.json>
python <skill>/scripts/workspace.py migrate --root <workspace> --plan <plan.json> --apply --record-dir <workspace>/Output/<管理主题>/Process/<批次>
python <skill>/scripts/workspace.py rollback --root <workspace> --journal <批次>/journal.json
```

`init`只补缺失文件，不覆盖；`audit`只读取指定工作区，除显式指定的JSON输出外不写文件；`migrate`默认只校验计划，`--apply`才执行，先校验路径、碰撞、哈希和编辑，写预备日志及原字节备份，失败回滚。先阅读 [references/migration.md](references/migration.md) 的计划格式和边界。

新工作区可从 [assets/PROJECT_PROGRESS.template.md](assets/PROJECT_PROGRESS.template.md) 取模板。跨工作区复用时，根据真实主题和工具调整登记表，不复制本技能来源工作区的医学名称、结果或审批记录。

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
