---
name: artifact-template-director-academic-lecture
description: "Create or refine the director's academic medical lecture presentations using a supplied outline, literature and clinical cases, while matching the retained or newly supplied PPT layout. Use for 主任专属讲课PPT、书馨主任学术报告、Director Academic Lecture, or explicit $artifact-template-director-academic-lecture. Analyze actual slide layouts and figure sizes, build an evidence-based narrative, retrieve original publication figures, and deliver chapter review HTML or editable PPTX as requested."
---

# Director Academic Lecture

主任专属学术讲课PPT。当前规则：Version V2。以讲者面向听众的学术表达组织内容，保留真实证据与用户已确认的排版。

## 默认输入、模板与优先级

- 用户已明确：没有特殊要求时，本次提供的《排版模板.pptx》就是后续不同主题主任专属PPT的通用模板。使用技能内完整的[assets/reference.pptx](assets/reference.pptx)，无需用户再次提供模板；读取[artifact-template.json](artifact-template.json)。保留的43页是版式资源，不是新报告页数要求。
- 后续主要输入为**ChatGPT思路＋Codex调研的文献支持**：前者决定内容主线、章节与讲述顺序，后者提供研究依据、公开来源和原图线索。调研HTML、论文PDF、文献表均可作为证据输入，关键结论与图片仍须核对原始来源。
- 病例、项目资料、其他PPT为用户提供时的可选补充；不因缺少病例或新模板而阻塞可完成的工作，不把旧主题病例和结论移入新主题。
- 当前明确要求优先于默认规则；新指定模板优先于保留模板。提纲与事实证据冲突时如实指出并作必要调整，不能为贴合提纲虚构事实。
- 输入和源模板只读，制作完整副本；固定技能目录与入口不改名，项目成果按连续V版本保存。

## 使用流程

1. **恢复范围与来源。** 查阅项目约定、最新进度和已确认版本；确定本次章节、交付格式、讲述对象及已有授权。先读[跨主题制作规则](references/transferable-rules.md)，这是作者已确认的通用要求。
2. **分析实际模板。** 配合已安装Presentations技能，读取[布局实测](references/layout-reference.md)。首次使用或模板改变时检查完整原生渲染；已有经过核验的分析与代表页可复用。观察正文、图文比例、图大小、字体、留白、页脚和院徽，不能只套颜色。旧模板科学内容不作为新主题证据。
3. **先说明思路。** 用紧凑框架给出全场逻辑、章节任务、每页问题、证据与前后衔接；按用户授权继续制作。仅要求局部精修时不重做全场规划；用户授权执行后不再增加确认步骤。
4. **填入证据与原图。** 按[证据与病例](references/evidence-and-cases.md)核查研究设计、人群/模型、结果、单位和适用范围。优先原文高清完整图，真实材料与解释文字共同支撑结论；不堆空泛概念，不全用自绘示意图。
5. **匹配布局与文字层级。** 使用模板母版和原生对象；保持各页风格一致，根据论证变化相邻页面布局。标题不标红，正文核心内容适量标红，小标题统一标志；保留有价值的总结及统一色框，避免固定标签和机械句式。
6. **按当前范围审核或交付。** 要求分章则分章，要先网页则先网页；已授权可编辑PPT则完成PPT。修改前后对照中区分真实旧版与新版，正式幻灯画面下方不附制作说明。只更新指定格式，不擅自联动HTML或Word。
7. **转换与验收。** 原生文字按语义段落建框，相邻视觉行属于同段时必须同框。保留字号、重点、行距、几何与图片比例；不以整页截图冒充可编辑。备注默认全部为空，讲稿按需独立交付。按[质量检查](references/quality-and-feedback.md)实际渲染PPT，整合后重新核对原提纲、重复内容、连续版式、页码和引用。

## 不可遗漏的默认项

- 默认引用为“期刊名．年份；卷(期)：页码或文章编号”，**不列作者、不用编号**；正文/图注的旧引用数字同步清除，保留科学数值、图号、页码及叙述中有意义的研究者姓名。多篇文献用分号或分行，必要时图下就近标明来源。用户另选编号制时，正文与页脚必须逐一对应。
- 非期刊来源写真实机构/平台、年份及记录标识，不编造卷期页码；私有病例资料不伪装成公开文献。
- 细化采用最小必要修改，保留用户接受的页面、字号和素材；不擅自重绘、删总结、加空泛收束句或后续研究方向。
- 总结默认深蓝色框、白色统一字体，文字水平/垂直居中；部分页面可采用模板左橙色小块＋右深蓝总结区。不要误改为整条黄色背景，不默认逐页添加“要点”标签。准确区分多个短语各自加框与整段套一个框。
- PPT备注不放讲稿、引用、制作日志或隐藏说明；来源追溯存独立清单。完整讲稿包按需交付左幻灯右讲稿HTML与可编辑Word，二者对应最终页序；仅需PPT时不额外生成或修改它们。
- 沿用已安装工具，不自动安装软件或技能，不上传或公开模板。实际验证后区分已生成、已验证与作者已接受；当前模板批准不等于所有未来内容自动获批。

## 资源

- [跨主题制作规则](references/transferable-rules.md)：完整十类规则，默认输入与编辑/转换注意点。
- [布局参数与代表页](references/layout-reference.md)：43页实测版式和图片尺寸。
- [证据与病例](references/evidence-and-cases.md)：原图提取、临床素材和证据强度。
- [质量检查与历史反馈](references/quality-and-feedback.md)：内容、视觉、审核和可编辑性检查。
- [来源与状态](references/provenance.md)：模板原名、哈希、作者确认及验证边界。
