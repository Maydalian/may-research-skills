# 另一台电脑安装指南

## 方法一：手动复制，适合只装一个技能

1. 仓库网页点绿色 **Code → Download ZIP**，解压到自己的文件夹。
2. 打开 `skills`，找到要用的技能，例如 `qpcr-analysis`。
3. 将整个 `qpcr-analysis` 文件夹复制到客户端的技能目录。不要只复制 `SKILL.md`。
4. 重启客户端或开启新会话，查看技能清单，再明确要求使用该技能完成任务。

| 客户端 | Windows 个人技能目录 | macOS / Linux 个人技能目录 |
|---|---|---|
| 当前 Codex 本地技能发现 | `%USERPROFILE%\.agents\skills` | `~/.agents/skills` |
| Claude Code 本地会话 | `%USERPROFILE%\.claude\skills` | `~/.claude/skills` |
| 使用 CODEX_HOME 旧路径的 Codex 配置 | 默认 `%USERPROFILE%\.codex\skills`，自定义时以 CODEX_HOME 为准 | 默认 `~/.codex/skills`，自定义时以 CODEX_HOME 为准 |

Windows 在资源管理器地址栏输入表中的路径即可；目录不存在可以手动新建。在 macOS Finder 使用“前往文件夹”。先核对客户端版本读取哪个目录，避免同名技能在两个路径重复安装。
Claude Code 的本地技能目录不等于 Claude 网页/Cowork 的账号技能；后者使用自己的上传或启用入口。其他客户端不能只凭名称判断兼容性，应检查其官方技能导入方式。

## 方法二：安装器，适合批量选择

需要 Python 3.10+。在包含 `install.py` 的解压目录打开 PowerShell；可在资源管理器地址栏输入 `powershell` 后回车。

```powershell
py -3 --version
py -3 install.py --list

# 只预览，不写入
py -3 install.py --client codex --skill literature-review --dry-run

# 安装一个或多个
py -3 install.py --client codex --skill literature-review
py -3 install.py --client codex --skill qpcr-analysis --skill western-blot-analysis

# 按功能模块安装；或明确选择全部 15 个
py -3 install.py --client codex --module literature
py -3 install.py --client codex --all

# Claude Code
py -3 install.py --client claude-code --skill nature-polishing

# 旧路径配置，只有客户端实际使用此路径时选择
py -3 install.py --client codex-legacy --skill literature-review

# 其他客户端：把路径换成其真实技能目录
py -3 install.py --dest "E:\MyClient\skills" --skill literature-review
```

macOS / Linux 在解压目录打开终端，例如：

```bash
python3 --version
python3 install.py --client codex --skill literature-review
python3 install.py --client claude-code --skill nature-polishing
```

模块名：`literature` 文献；`analysis` 实验；`figures` 图片；`writing` 写作汇报；`projects` 项目管理。

如果没有 Python，先用手动复制即可；需要运行分析脚本时再配置相应运行环境。安装器不会代你安装 Python、R、WPS、Illustrator 或付费服务。

## 更新与恢复

重新下载仓库或在 GitHub Desktop 执行 Pull，进入更新后的仓库目录：

```powershell
py -3 install.py --client codex --skill literature-review --update
```

旧技能移动到技能目录旁边的 `skills-backups/V1/`，下次递增 V2；安装器打印准确备份路径。目标已有同名技能但不加 `--update` 会停止，不覆盖。更新失败会尝试恢复已替换目录；若进程被强制终止或断电，请使用打印位置旁的备份手动恢复。需要回退时关闭客户端，先把新技能移到其他文件夹保存，再将备份中完整旧技能复制回去。

不要把备份放在客户端扫描的 `skills` 里面，防止出现重复技能。安装器不自动同步你在其他电脑的修改；修改应回到仓库核对后提交。

## 如何确认可用

开启新会话，请客户端列出技能，确认能看到所选名称。然后提供真实输入并明确指定使用该技能。可先用项目结构技能检查空白测试项目；不要用未经确认的数据执行统计分析。

“已安装”只表示技能文件放到了目标目录；第三方 API、桌面软件及科学分析流程仍须单独验证。参阅每个包的 `PORTABILITY.md`。

安装目录依据官方说明核查于 2026-12-03：[Codex 本地技能](https://learn.chatgpt.com/docs/build-skills)、[Claude Code 技能](https://code.claude.com/docs/en/skills)。客户端后续更新时以其官方说明为准。

## 主任专属讲课PPT

见[专用使用说明](DIRECTOR_ACADEMIC_LECTURE.md)。可下载完整仓库后用现有安装器选择`artifact-template-director-academic-lecture`，或从Version V3发布下载其单技能ZIP，手动复制完整文件夹。模板、预览和规则必须一起保留。
