# 平台与依赖

安装器只使用 Python 标准库，设计支持 Windows、macOS、Linux；本轮仅在 Windows 真机验证。技能提示词可被兼容客户端读取，不意味着其中所有工具都由该客户端提供。

| 技能 | 执行范围与限制 |
|---|---|
| literature-review | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| research-paper-close-reading-html | 静态 HTML 阅读可跨平台。交互问答服务器目前调用本机已登录的 Codex CLI；安装到 Claude Code 等客户端不会自动替换问答后端。缺少 Codex 时使用静态阅读，不宣称实时问答可用。 |
| nature-ref-verifier | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| qpcr-analysis | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| western-blot-analysis | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| final-advanced-volcano-plot | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| method-explainer-diagram | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| nature-figure | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| cell-lct | 现有 Illustrator 自动操作使用 Windows COM/PowerShell，密钥保护使用 Windows DPAPI。Windows 需要安装并登录 Adobe Illustrator；macOS 可参考 JSX 与流程，但自动控制尚未适配；Linux 不支持此桌面自动流程。外部图像 API 需自行配置，不包含任何密钥。 |
| scientific-figure-illustrator | 需要客户端图像生成能力与 Adobe Illustrator。Windows/macOS 的实际软件操作取决于客户端提供的控制接口；本包未实现通用桌面控制，Linux 不支持 Adobe Illustrator 原生桌面流程。补充面板 HTML 构建器可跨平台使用，需 Pillow。 |
| nature-polishing | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| template-to-wps-pptx | 完整流程依赖 Windows WPS 演示与 COM/PowerShell。macOS/Linux 可使用 Python 的 PPTX 检查工具，但不支持所附 WPS 自动渲染链；需要另行适配桌面导出。 |
| general-research-project-structure | 新增 scripts/project_structure.py 为 Python 标准库跨平台初始化/检查工具；原 PowerShell 脚本保留给 Windows。初始化只新增缺失的 Input、Output 和进度文件，不移动原始数据。 |
| temporary-multifunction-workspace | 流程与文件组织可移植。Python/R、绘图、PDF、LaTeX、联网检索等依赖按实际任务配置；客户端须支持读取本地技能及相应工具。安装器不自动安装这些依赖。 |
| artifact-template-director-academic-lecture | 完整43页模板已内置；需要客户端PPT编辑/原生渲染、文献检索及PDF提图能力。Windows资源与安装验证通过，macOS/Linux未真机验证；字体和演示软件未打包。 |

## 运行依赖按任务准备

- 文献检索/核验需要网络及客户端实际提供的搜索工具；文献 API 的额度、密钥政策以服务方现状为准。
- 火山图及部分实验脚本使用 NumPy、pandas、matplotlib、openpyxl 等；WB 处理还可能需要 Pillow。以所选脚本的实际导入为准，不一次安装所有库。
- Python/R 科研作图按项目使用相应环境，不为跨平台打包更改统计方法或科学阈值。
- 方法图和补充图库可能需要 Pillow、SVG 渲染依赖；PPTX 检查/联系表按脚本准备 python-pptx、Pillow 等。
- LaTeX 编译、字体、PDF 渲染器、Illustrator/WPS、Codex CLI、客户端图像生成和外部 API 都不是本仓库内置的软件。

模板和说明中的英文字体、中文字体可能在新系统不存在，应选择可用且获许可的字体，实际渲染后核对布局。外部 API 密钥应在新电脑安全配置，不提交到 GitHub。

## 本轮验证边界

已验证范围记录于随发布交付的本地 QA 报告：文件结构、Python 语法、安装器的选择/冲突/备份/回滚行为、资源路径与通用模板。没有执行完整 qPCR/WB 分析、文章检索、外部图像 API 或 Illustrator/WPS 自动流程。macOS/Linux 需后续真机验证；不能用 Windows 测试代替。
