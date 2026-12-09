# 主任专属讲课PPT

技能名：`artifact-template-director-academic-lecture`；技能Version V2，首次加入仓库封装Version V3。

## 安装与使用

完整仓库已含安装器，可用：

```powershell
py -3 install.py --client codex --skill artifact-template-director-academic-lecture
```

客户端实际读取旧路径配置时用`--client codex-legacy`；其他路径按[安装指南](INSTALL.md)选择。已安装同名技能要更新时添加`--update`，安装器先备份。单技能ZIP不含安装器，应复制整个解压后的技能目录。

调用示例：

```text
使用 $artifact-template-director-academic-lecture。
根据我提供的ChatGPT思路和Codex文献调研，沿用技能内默认模板制作主任讲课PPT。
先说明整体讲述逻辑，按我指定的部分审核，最后按要求交付可编辑PPT。
```

若明确要求直接完成或仅修改PPT，按该次授权执行，不额外增加审批步骤，也不联动修改HTML/Word。

## 默认素材和规则

- 模板完整保存在`skills/artifact-template-director-academic-lecture/assets/reference.pptx`，43页仅作为布局资源，不是新报告页数要求；后续无需重复提供模板。用户新指定模板优先。
- ChatGPT思路控制主线，Codex调研提供文献支持和原图线索；病例可选。新主题需要重新核对文献，不能复制模板旧主题的事实。
- 先规划章节及页间衔接；图与文字共同解释，原文高清图优先，版式保持统一但避免连续机械重复。
- 保留已确认字号、图片比例、重点标红和总结框；标题不标红，小标题统一提示，总结文字居中。
- 参考文献默认不列作者和编号，使用期刊、年份、卷期和页码/文章编号；正文旧引用编号同步清除。
- 按语义段落建立原生可编辑文本框，不逐视觉行拆框；PPT备注为空，讲稿按需独立输出。

完整十类规则见[transferable-rules.md](../skills/artifact-template-director-academic-lecture/references/transferable-rules.md)。

## 验证与权利范围

已核对模板资源、相对链接与安装复制。目标设备的PowerPoint/LibreOffice、字体、文献检索和提图工具需要自行具备；新主题报告仍须实际渲染验证。模板和科学图版权归各自权利人，见[来源说明](../skills/artifact-template-director-academic-lecture/NOTICE.md)。
