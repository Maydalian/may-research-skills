"""Author's SCI writing report: rationale, writing models, manuscript last.

Each paragraph selects two or three columns from actual text equality, not
artifact version labels. Historical artifacts are never needed at render time.
"""
import difflib
import html
import json

CSS = '''*{box-sizing:border-box}body{margin:0;background:#f3f6f8;color:#253b4b;font:16px/1.85 "Segoe UI","Microsoft YaHei",sans-serif}main{max-width:1540px;margin:auto;padding:28px}h1{font-size:28px;color:#193d52}h2{font-size:23px;border-top:2px solid #cadce6;padding-top:20px;margin-top:36px}h3{font-size:19px}h4{font-size:17px}p{margin:12px 0}a{color:#086c91;overflow-wrap:anywhere}.status{color:#5b6d79;font-size:14px}.scroll{overflow:auto;margin:16px 0}table{border-collapse:collapse;width:100%;background:white;table-layout:fixed}td,th{padding:13px;border:1px solid #d7e2e8;vertical-align:top;text-align:left;overflow-wrap:anywhere}th{background:#e8f0f4}.triple{min-width:1140px}.bilingual{min-width:760px}.manuscript td{white-space:pre-wrap}.inserted,ins{color:#b31b26;background:#fff0f1;text-decoration:none}del{color:#b31b26;background:#fff0f1}button{font:inherit;padding:7px 14px;border:1px solid #a6bdca;border-radius:5px;background:#fff;cursor:pointer}textarea{width:100%;min-height:140px}blockquote{border-left:4px solid #498b99;padding:8px 18px;margin:15px 0;background:#fff}#copy-status{padding-left:12px}@media(max-width:650px){main{padding:15px 12px}h1{font-size:24px}body{font-size:15px}.support-table{min-width:780px}}'''

def marked(old, new, side):
    """Exact character diff; deleted text remains only in the old column."""
    prefix=0
    while prefix<min(len(old),len(new)) and old[prefix]==new[prefix]:prefix+=1
    suffix=0
    while suffix<min(len(old)-prefix,len(new)-prefix) and old[len(old)-suffix-1]==new[len(new)-suffix-1]:suffix+=1
    om=old[prefix:len(old)-suffix if suffix else len(old)]
    nm=new[prefix:len(new)-suffix if suffix else len(new)]
    result=[html.escape(old[:prefix])]
    for op,a,b,c,d in difflib.SequenceMatcher(None,om,nm,autojunk=False).get_opcodes():
        text=om[a:b] if side=='old' else nm[c:d]
        if not text:continue
        escaped=html.escape(text)
        result.append(escaped if op=='equal' else ('<del>'+escaped+'</del>' if side=='old' else '<ins>'+escaped+'</ins>'))
    if suffix:result.append(html.escape(old[-suffix:]))
    return ''.join(result)

def paragraph_block(block):
    en,zh=block['english'],block['chinese'];old_en=block.get('previous_english');old_zh=block.get('previous_chinese')
    has_previous=old_en is not None and old_zh is not None
    changed=has_previous and (en!=old_en or zh!=old_zh)
    cols=['前版英文（删除标红）','当前英文（新增／替换标红）','当前中文（新增／替换标红）'] if changed else ['当前英文','当前中文']
    content=[marked(old_en,en,'old'),marked(old_en,en,'new'),marked(old_zh,zh,'new')] if changed else [html.escape(en),html.escape(zh)]
    classes=['old-text','new-text','chinese'] if changed else ['new-text','chinese']
    label='本段有正文改动，显示相邻版本对照。' if changed else ('本段正文未改，仅展示当前版本。' if has_previous else '首次正文，仅展示当前版本。')
    table='<table class="manuscript '+('triple' if changed else 'bilingual')+'"><thead><tr>'+''.join('<th>'+t+'</th>' for t in cols)+'</tr></thead><tbody><tr>'+''.join('<td class="'+cl+'">'+t+'</td>' for cl,t in zip(classes,content))+'</tr></tbody></table>'
    return '<article class="body-block" data-changed="'+str(bool(changed)).lower()+'"><h3>'+html.escape(block['title'])+'</h3><p class="status">'+label+'</p><div class="scroll">'+table+'</div></article>'

def render_report(title,version,rationale_html,references_html,blocks):
    """references_html contains models, evidence, citations, reasons and checks.
    No report sections are appended after manuscript prose.
    """
    body=''.join(paragraph_block(b) for b in blocks)
    copytext='\n\n'.join(b['english'] for b in blocks)
    payload=json.dumps(copytext,ensure_ascii=False).replace('<','\\u003c')
    script='''const text=PAYLOAD;document.querySelector('#copy').addEventListener('click',async()=>{let ok=false;try{await navigator.clipboard.writeText(text);ok=true}catch(e){let t=document.createElement('textarea');t.value=text;document.body.append(t);t.select();try{ok=document.execCommand('copy')}catch(e){}t.remove()}document.querySelector('#copy-status').textContent=ok?'已复制英文正文':'请手动复制';document.querySelector('#manual').hidden=ok;if(!ok)document.querySelector('#manualtext').value=text;});'''.replace('PAYLOAD',payload)
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title+' · Version '+version)+'</title><style>'+CSS+'</style></head><body><main><h1>'+html.escape(title)+'</h1><p class="status">Version '+html.escape(version)+'</p><section id="rationale"><h2>1. 撰写思路框架</h2>'+rationale_html+'</section><section id="writing-models"><h2>2. 写作参考文章与借鉴方式</h2>'+references_html+'</section><section id="manuscript"><h2>3. 正文</h2><button id="copy">复制英文正文</button><span id="copy-status" role="status"></span><div id="manual" hidden><p>自动复制失败，请手动复制。</p><textarea id="manualtext"></textarea></div>'+body+'</section></main><script>'+script+'</script></body></html>'


FRAMEWORK_CSS = """.framework{display:grid;gap:12px}.framework-row{display:grid;grid-template-columns:repeat(var(--columns),minmax(0,1fr));gap:16px}.framework-card{background:white;border:1px solid #c8dce5;border-top:4px solid #387d8b;border-radius:8px;padding:16px 20px;min-width:0}.framework-card h3{margin:0 0 8px;color:#174c60}.framework-card ul{margin:0;padding-left:20px}.framework-card li+li{margin-top:6px}.framework-arrow{text-align:center;font-size:24px;line-height:1;color:#387d8b}.framework-row:last-child .framework-card{background:#edf5f7}@media(max-width:700px){.framework-row{grid-template-columns:1fr}.framework-card{padding:14px}}"""
CSS += FRAMEWORK_CSS

def rationale_framework(rows):
    """Rows of parallel cards; each card has a title and short plain-text items.
    Use actual argument structure; no compulsory number of steps or branches.
    """
    result=[]
    for row in rows:
        cards=[]
        for card in row:
            cards.append('<div class="framework-card"><h3>'+html.escape(card['title'])+'</h3><ul>'+''.join('<li>'+html.escape(t)+'</li>' for t in card['items'])+'</ul></div>')
        result.append('<div class="framework-row" style="--columns:'+str(len(row))+'">'+''.join(cards)+'</div>')
    return '<div class="framework" aria-label="撰写思路框架">'+ '<div class="framework-arrow" aria-hidden="true">↓</div>'.join(result)+'</div>'


COMPACT_FRAMEWORK_CSS = """.compact-framework{display:grid;grid-template-columns:repeat(var(--steps),minmax(0,1fr));gap:24px;margin:10px 0 18px}.compact-card{position:relative;min-width:0;padding:10px 13px;background:#fff;border:1px solid #bdd3de;border-top:3px solid #387d8b;border-radius:6px;font-size:14px;line-height:1.6}.compact-card h3{font-size:15px;margin:0 0 5px;color:#174c60}.compact-card p{margin:0}.compact-card:not(:last-child)::after{content:'→';position:absolute;right:-21px;top:calc(50% - 13px);font-size:20px;color:#387d8b}.compact-card:last-child{background:#edf5f7}#rationale h2{margin-top:22px;padding-top:14px}@media(max-width:900px){.compact-framework{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.compact-card:not(:last-child)::after{display:none}}@media(max-width:460px){.compact-framework{gap:10px}.compact-card{padding:9px 10px}.compact-card h3{font-size:14px}}"""
CSS += COMPACT_FRAMEWORK_CSS

def compact_rationale_framework(cards):
    """Compact horizontal sequence. Keep card text short; put detail in module 2.
    Desktop uses one row; narrow screens wrap to retain legibility.
    """
    return '<div class="compact-framework" style="--steps:'+str(len(cards))+'" aria-label="撰写思路框架">'+''.join('<div class="compact-card"><h3>'+html.escape(c['title'])+'</h3><p>'+html.escape(c['text'])+'</p></div>' for c in cards)+'</div>'
