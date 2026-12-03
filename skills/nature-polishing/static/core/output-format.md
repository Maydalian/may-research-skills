# Output format

Default output:

1. The polished text as plain prose, not in a code block.
2. `Revision notes:` with `3-5` short bullets on the major structural and stylistic changes.
3. If the rewrite changed section logic, say so explicitly.

If the user asks for side-by-side revision, provide:

- `Original`
- `Polished`
- `Why changed`

If any paragraph's structural problem could not be fixed without inventing content, say so under `Revision notes:` instead of papering over it.

## SCI写作报告固定版式（2026-11-10；覆盖此前无条件展示旧稿的规则）

- 报告依次为：①本段/本节的撰写思路，说明论点、证据推进及收束；②写作参考文章、具体段落位置及借鉴方式；③正文，放在最后。首项不能用修改日志或版本状态代替写作思路。写作范本与机制支持文献分开；证据表、统计核查、参考文献、修改原因可放在第二模块的相应子项。
- 逐段以实际中英文正文差异判断，不能只看文件版本号。正文未改或首次撰写：只显示当前英文/当前中文两列，不出现旧正文；正文有改动：前版英文/当前英文/当前中文三列。旧英文删除红色删除线，当前新增/替换红色。一个报告中，改动段可三列、未改段两列；布局或说明变化不触发正文对照。旧版文件保留，但不在当前页重复铺开。
- 连续单页HTML，模块上下排列，不分页、不用页签隐藏；窄屏对照容器内横向滚动。每项正文修改说明原因与来源；只作必要的最小修改。
- 作者正文不自动添加“探索性研究/探索性分析/exploratory”定性。直接写实测观察，以条件性推理和具体验证需求限定解释；仍如实交代分析单位、FDR、预设/事后性质、样本量及缺少的验证，删除标签不等于证据升级。外部文献原有术语照实介绍，不声称高分文章从不使用该词。
- 通用实现：`../../assets/manuscript-writing-report/V3/render_report_V3.py`；版式说明同目录README.md。首次/未改/新增/删除/仅翻译变化均须核对列数、原文恢复和红色覆盖。项目复制使用，不以项目具体生物学结论更新通用模板。
<!-- sci_writing_report_layout_V1 -->

## 顶部撰写思路框架

使用随包 V3 模板的 `compact_rationale_framework(cards)`：短标题与一至两行短句按论证顺序连接，桌面紧凑排列，窄屏可折行。详细证据和解释放第二模块；正文实际差异决定两列或三列。
