# GitHub 页面中文说明

GitHub 仓库可以理解为“带修改历史的网络文件夹”。GitHub Desktop 是电脑上的同步工具，GitHub 网页是查看与下载入口。

| 页面名称 | 含义 | 本仓库常用操作 |
|---|---|---|
| 仓库标题 | 账号名 / 仓库名 | 确认进入你自己的仓库 |
| Code 页签 | 文件与首页 | 平时主要使用这里 |
| README | 首页说明书 | 查看 5 个功能模块，点击技能名称 |
| skills 文件夹 | 技能本体 | 每个子文件夹是一个技能 |
| SKILL.md | 技能说明入口 | 可读，但安装需复制完整目录 |
| 绿色 Code 按钮 | 下载与克隆 | Download ZIP 下载整个仓库 |
| Releases | 正式发布附件 | 只有维护者创建发布后才有内容 |
| Commits / History | 修改历史 | 查看何时改了哪些文件 |
| Issues | 问题与建议 | 记录安装失败、需求和待办 |
| Pull requests | 合并请求 | 别人提改动时审核；日常下载无需使用 |
| Settings | 仓库设置 | 可见性、权限等；普通下载无需进入 |
| Public / Private | 公开 / 私有 | 公开可方便下载；私有通常需要登录授权 |

## 在 GitHub Desktop 发布已准备的本地仓库

此段适用于尚未由助手通过授权连接发布的情况。若仓库已经发布，不要再新建同名副本。

1. **File → Add local repository…**（添加本地仓库），选中交付的 `may-research-skills` 文件夹。不要选择上层整个工作区。
2. 左侧 Changes 会显示准备的技能文件。若尚无提交，在 Summary 输入 `Prepare selected research skills V2`，点击 **Commit to main**。如果要求作者信息，使用你自己的 GitHub 账号信息。
3. 点击 **Publish repository**，名称用 `may-research-skills`。
4. 这次作者选择公开：取消勾选 **Keep this code private**，确认发布。
5. 点 **Repository → View on GitHub** 打开网页。核对首页、14 个技能目录与 Public 标记。
6. 复制浏览器中的仓库网址，用于其他电脑下载；未来有修改时 Commit，再点 Push origin 上传。

公开发布前不加入患者数据、项目原始输入、密码或私有配置；当前交付仓库的边界只包含技能、通用模板与文档。第三方组件保留自己的许可。

## 日后更新

在修改技能的电脑：修改文件 → 查看 Changes → Commit → Push origin。
在另一台电脑：Fetch origin → 如果有更新则 Pull origin → 运行安装器 `--update` 更新对应技能。下载仓库或 Pull 不会自动更新客户端技能目录。

参考：[GitHub 下载文件](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-files-from-github)、[从 Desktop 添加本地仓库](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-a-repository-from-your-local-computer-to-github-desktop)、[从 Desktop 发布仓库](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-an-existing-project-to-github-using-github-desktop)。
