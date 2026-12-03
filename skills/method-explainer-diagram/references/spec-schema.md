# 图稿配置与渲染

`render_diagram.py` 读取 UTF-8 JSON，将已绘制的每步 SVG、方法学解释和操作流程组合为 SVG / PNG。所有路径相对配置文件解析，不依赖个人工作区。不会绘制科学图形或执行所解释的方法。

## 配置

```json
{
  "title": "方法名：一句话说明要解决的问题",
  "subtitle": "输入 → 核心处理 → 输出",
  "stages": [
    {
      "title": "步骤短标题",
      "diagram": "stage-01.svg",
      "method": "先说明这个步骤的算法或实验依据，再说明如何获得输出。",
      "operations": ["操作一", "操作二", "操作三"]
    }
  ],
  "groups": [{"label": "上游准备", "start": 1, "end": 2}],
  "callout": {
    "title": "关键量是什么？",
    "lines": ["定义与来源。", "计算方式、单位或受哪些设定影响。"]
  },
  "takeaway": "方法结果应如何理解的一句话。",
  "footnote": "教学示意｜图中对象为原理图",
  "sources": [{"title": "核对来源", "url": "https://example.org/official-method"}]
}
```

其中 title、stages 为必填。每步必须有 title、diagram、method、operations。diagram 是真实存在且有 viewBox 的自包含 SVG，不接受未替换的占位图。method 可为一段文字或显式换行的字符串列表。operations 推荐 3–4 个短动作。

groups 可省略，使用从 1 开始的步骤号且不能跨渲染行。callout/takeaway/subtitle 可省略；不用为填满版面强行加说明。sources 仅保存到核查 JSON，不印成长段引文。脚本自动按内容换行，过长时停止并提示缩短，避免静默缩小文字。

## 命令

```text
python <skill>/scripts/render_diagram.py --spec <spec.json> --out <Figures/method_V1>
python <skill>/scripts/render_diagram.py --spec <spec.json> --out <Figures/method_V1> --channel msedge
python <skill>/scripts/render_diagram.py --spec <spec.json> --out <Figures/method_V1> --svg-only
```

`--out` 不带扩展名。默认生成 `.svg`、`.png` 和 `.qa.json`。目标存在时拒绝覆盖；确需重建相同版本时可用 `--overwrite`。两列以上按行排列，超过五步自动分行，跨行仅按编号阅读，不画含混的回绕箭头。需要更复杂拓扑时直接调整原生源或采用适合该方法的布局。

PNG 导出依赖 `playwright`；默认 Windows 尝试 Edge，其他系统尝试 Playwright Chromium。用 `--channel` 或 `--browser-executable` 选择浏览器。原生 SVG 不依赖浏览器。字体优先 Microsoft YaHei、PingFang SC、Noto Sans CJK SC；导出时需系统中有能显示中文的字体。

完成后实际打开 PNG 检查，不以 `.qa.json` 中的边界检查代替科学和视觉审阅。导出的可编辑 SVG 包含各步骤的矢量对象及文字，后续修订从源或配置开始。
