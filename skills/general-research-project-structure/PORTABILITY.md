# 安装与兼容性

新增 scripts/project_structure.py 为 Python 标准库跨平台初始化/检查工具；原 PowerShell 脚本保留给 Windows。初始化只新增缺失的 Input、Output 和进度文件，不移动原始数据。

复制整个技能文件夹（含 SKILL.md、脚本和资源），不要只复制 SKILL.md。随包相对路径按引用文件所在目录或文中明确的技能根目录解析。Windows 已检查发布包结构和安装工具；macOS/Linux 未进行真机测试。科学分析、在线服务和桌面软件流程没有在本轮执行端到端测试。

当前包保留原有作者与版本信息；发布副本的封装版本为 Version V2。
