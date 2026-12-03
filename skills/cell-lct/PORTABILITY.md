# 安装与兼容性

现有 Illustrator 自动操作使用 Windows COM/PowerShell，密钥保护使用 Windows DPAPI。Windows 需要安装并登录 Adobe Illustrator；macOS 可参考 JSX 与流程，但自动控制尚未适配；Linux 不支持此桌面自动流程。外部图像 API 需自行配置，不包含任何密钥。

复制整个技能文件夹（含 SKILL.md、脚本和资源），不要只复制 SKILL.md。随包相对路径按引用文件所在目录或文中明确的技能根目录解析。Windows 已检查发布包结构和安装工具；macOS/Linux 未进行真机测试。科学分析、在线服务和桌面软件流程没有在本轮执行端到端测试。

当前包保留原有作者与版本信息；发布副本的封装版本为 Version V2。
