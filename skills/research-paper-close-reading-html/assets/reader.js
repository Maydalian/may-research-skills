(() => {
  'use strict';
  const host = document.getElementById('research-reader-widget');
  const root = host.attachShadow({mode:'open'});
  root.innerHTML = `<style>${window.RESEARCH_READER_CSS}</style>
    <button id="launcher" aria-expanded="false" aria-controls="panel">✦ 随时提问</button>
    <aside id="panel" hidden aria-label="文献精读提问窗口">
      <header><div><h2>边读 · 边问</h2><p>理解方法，追溯证据，保留每一次追问</p></div><button id="close" aria-label="收起提问窗口">×</button></header>
      <div class="context"><div class="eyebrow">本次问题的阅读位置</div><div class="row"><select id="section" aria-label="引用章节"></select><button id="locate" title="引用当前阅读位置">当前章节</button></div><div id="quote" hidden></div><button id="remove-quote" hidden>移除选中文字</button></div>
      <div id="status" role="status">正在检测问答连接…</div>
      <div id="messages" role="log" aria-live="polite" aria-label="提问记录"></div>
      <div id="notice" role="status"></div>
      <div class="composer"><textarea id="question" aria-label="输入文献问题" placeholder="例如：这个比较的统计单位是细胞，还是患者？" maxlength="6000"></textarea><div class="actions"><span class="hint">Ctrl / ⌘ + Enter 发送 · Esc 收起</span><button id="send" class="primary">发送问题</button></div></div>
      <div class="tools"><button id="export">导出问答 MD</button><button id="backup">备份 JSON</button><button id="import">导入记录</button><button id="clear">清空记录</button><button id="reconnect">重新连接</button><input id="file" type="file" accept="application/json,.json" hidden></div>
    </aside>`;
  const $ = id => root.getElementById(id);
  const config = window.RESEARCH_READER_CONFIG;
  const key = 'research-reading:' + config.documentId;
  let records = [], selected = '', connected = false, token = '', busy = false;
  let previousFocus = null, originalMargin = null;
  const textOf = el => {
    const copy = el.cloneNode(true);
    copy.querySelectorAll('textarea[readonly]').forEach(n => n.replaceWith(document.createTextNode(n.value || n.textContent)));
    copy.querySelectorAll('script,style,nav,button,textarea,input,select,#research-reader-widget').forEach(n => n.remove());
    return (copy.textContent || '').replace(/[ \t]+/g,' ').replace(/\n{3,}/g,'\n\n').trim();
  };
  let sections = Array.from(document.querySelectorAll('main section,article section'));
  if (!sections.length) sections = Array.from(document.querySelectorAll('section'));
  // Avoid sending nested sections twice.
  sections = sections.filter(el => !sections.some(other => other !== el && other.contains(el)));
  if (!sections.length) sections = [document.querySelector('main') || document.querySelector('article') || document.body];
  const corpus = sections.map((el,i) => {
    if (!el.id) { let id='reading-part-'+(i+1); while(document.getElementById(id)) id+='x'; el.id=id; }
    const title=(el.querySelector('h1,h2,h3') || {}).textContent || '全文';
    const option = document.createElement('option'); option.value=String(i);option.textContent=title; $('section').append(option);
    return {el,id:el.id,title,text:textOf(el)};
  });
  function currentSection() {
    let best=0;
    corpus.forEach((c,i) => {if(c.el.getBoundingClientRect().top <= 180) best=i;});
    $('section').value=String(best);
  }
  function notice(t) { $('notice').textContent=t; }
  function save() {
    try { localStorage.setItem(key,JSON.stringify({documentId:config.documentId,records,draft:$('question').value})); }
    catch(e) { notice('浏览器未保存记录。可导出 MD 或 JSON；页面阅读不受影响。'); }
  }
  function validRecords(data) {
    return data && data.documentId === config.documentId && Array.isArray(data.records) && data.records.length<=2000 && data.records.every(r => r && ['user','assistant','note'].includes(r.role) && typeof r.text==='string' && r.text.length<=100000 && typeof r.section==='string' && typeof r.time==='string');
  }
  try { const old=JSON.parse(localStorage.getItem(key)||'null');if(validRecords(old)){records=old.records;$('question').value=typeof old.draft==='string'?old.draft.slice(0,6000):'';} } catch(e) {notice('无法恢复浏览器记录；可以导入以前的 JSON 备份。');}
  function render() {
    $('messages').replaceChildren();
    if(!records.length){
      const intro=document.createElement('div');intro.className='intro';
      intro.innerHTML='<h3>把不懂的地方留在这里</h3><p>选中正文中的一句话，再点右下角「随时提问」。问题会带上选中文字、当前章节和相关报告内容。</p><p>回答依据本页文字；没有提供的原文、补充材料及图像细节会明确标为未核验。</p><div class="chips"><button>用直白的话解释这段方法</button><button>这张图能支持什么结论？</button><button>这里的分母和统计单位是什么？</button></div>';
      intro.querySelectorAll('button').forEach(b=>b.onclick=()=>{$('question').value=b.textContent;$('question').focus();save();});$('messages').append(intro);
    }
    for(const r of records){
      const el=document.createElement('div');el.className='message '+r.role;
      const label=document.createElement('span');label.className='label';label.textContent=({user:'我的问题',assistant:'AI 解读 · 请核对证据',note:'状态'})[r.role];el.append(label);
      const content=document.createElement('div');content.textContent=r.text;el.append(content);
      if(r.quote){const q=document.createElement('div');q.className='hint';q.textContent='引用：'+r.quote;el.append(q);}
      const c=corpus.find(c=>c.id===r.section);
      if(c){const b=document.createElement('button');b.className='source-link';b.textContent='↗ '+c.title;b.onclick=()=>{c.el.scrollIntoView({behavior:'smooth'});$('section').value=String(corpus.indexOf(c));};el.append(b);}
      $('messages').append(el);
    }
    $('messages').scrollTop=$('messages').scrollHeight;
  }
  function fitReading() {
    if(originalMargin===null)originalMargin=document.body.style.marginRight;
    document.body.style.marginRight=host.hasAttribute('open')&&innerWidth>=1100?'486px':originalMargin;
  }
  function openPanel(){previousFocus=document.activeElement;host.setAttribute('open','');$('panel').hidden=false;$('launcher').hidden=true;$('launcher').setAttribute('aria-expanded','true');if(!selected)currentSection();fitReading();$('question').focus();}
  function closePanel(){host.removeAttribute('open');$('panel').hidden=true;$('launcher').hidden=false;$('launcher').setAttribute('aria-expanded','false');fitReading();(previousFocus&&previousFocus.isConnected?previousFocus:$('launcher')).focus();}
  $('launcher').onclick=openPanel;$('close').onclick=closePanel;
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&host.hasAttribute('open'))closePanel();});
  window.addEventListener('resize',fitReading);
  function showQuote(){ $('quote').textContent=selected;$('quote').hidden=!selected;$('remove-quote').hidden=!selected; }
  function captureSelection(){
    const sel=window.getSelection();if(!sel||sel.isCollapsed||!sel.anchorNode)return;
    if(sel.anchorNode.getRootNode()!==document)return;
    const value=sel.toString().trim();if(!value)return;
    selected=value.slice(0,6000);const el=sel.anchorNode.parentElement;
    const i=corpus.findIndex(c=>c.el.contains(el));if(i>=0)$('section').value=String(i);showQuote();
  }
  document.addEventListener('mouseup',captureSelection);
  document.addEventListener('keyup',captureSelection);
  $('remove-quote').onclick=()=>{selected='';showQuote();};$('locate').onclick=currentSection;
  function context(question) {
    const idx=Number($('section').value), words=(question+' '+selected).toLowerCase().match(/[a-z0-9_-]{2,}|[\u3400-\u9fff]{2}/g)||[];
    const ranked=corpus.map((c,i)=>({c,i,score:words.reduce((s,w)=>s+(c.text.toLowerCase().includes(w)?1:0),0)})).sort((a,b)=>(b.i===idx?10000:b.score)-(a.i===idx?10000:a.score));
    let left=65000;const chunks=[];
    for(const {c} of ranked){if(left<=0)break;const t=c.text.slice(0,Math.min(left,20000));chunks.push({id:c.id,title:c.title,text:t,truncated:t.length<c.text.length});left-=t.length;}
    return {documentTitle:document.title,section:corpus[idx].id,selection:selected,chunks,coverage:'仅报告文字；不含原始图像像素、未嵌入的PDF或补充文件。章节超过预算时截断。',totalSections:corpus.length};
  }
  async function connect() {
    connected=false;token='';$('send').textContent='记录问题';
    if(location.protocol==='file:'){$('status').textContent='离线阅读 · 可记录问题和导出。运行配套启动脚本，并打开终端显示的网址即可 AI 问答。';return;}
    try{
      const response=await fetch('/api/status',{cache:'no-store'});if(!response.ok)throw new Error();const s=await response.json();
      if(s.documentId!==config.documentId)throw new Error('报告与服务不匹配');
      connected=s.backend==='codex'&&s.available;token=s.token;
      $('status').textContent=connected?'本机桥接已连接（模型需发送验证）· 发送时提交相关报告文字和最近 12 条问答；回答可能需要片刻。':'记录模式 · 当前服务未启用 Codex，问题可以保存和导出。';
      $('send').textContent=connected?'发送问题':'记录问题';
    }catch(e){$('status').textContent='问答服务未连接 · 仍可记录问题。启动配套服务后点击「重新连接」。';}
  }
  function push(role,text,section,extra={}){records.push({role,text,section,time:new Date().toISOString(),...extra});save();render();}
  async function send(){
    const question=$('question').value.trim();if(!question||busy)return;
    const ctx=context(question), quote=selected;
    const history=records.filter(r=>r.role==='assistant'||r.role==='user'&&r.sent).slice(-12).map(r=>({role:r.role,text:r.text,section:r.section,quote:r.quote||''}));
    push('user',question,ctx.section,{quote,sent:connected});const questionRecord=records[records.length-1];$('question').value='';save();
    if(!connected){push('note','已记录，尚未发送给 AI。连接服务后可重新输入此问题，或导出交给助手。',ctx.section);return;}
    busy=true;$('send').disabled=true;notice('正在阅读相关章节并回答…');
    try{
      const response=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json','X-Reader-Token':token},body:JSON.stringify({question,context:ctx,history})});
      const result=await response.json();if(!response.ok)throw new Error(result.error||'请求失败');
      if(typeof result.answer!=='string'||!result.answer.trim())throw new Error('服务没有返回答案');
      push('assistant',result.answer,ctx.section);notice('');
    }catch(e){questionRecord.sent=false;push('note','本次未获得回答：'+e.message+'。问题已保留，可重试。',ctx.section);if(!$('question').value)$('question').value=question;save();notice('连接失败或回答超时；没有生成占位答案。');}
    finally{busy=false;$('send').disabled=false;}
  }
  $('send').onclick=send;$('question').oninput=save;
  $('question').onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)&&!e.isComposing){e.preventDefault();send();}};
  $('reconnect').onclick=()=>{if(!busy)connect();};
  function download(text,name,type){const url=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  $('backup').onclick=()=>download(JSON.stringify({version:1,documentId:config.documentId,title:document.title,records,draft:$('question').value},null,2),'文献问答记录.json','application/json');
  $('export').onclick=()=>download('# '+document.title+' · 问答记录\n\n'+records.map(r=>'## '+({user:'问题',assistant:'AI 回答（需核对证据）',note:'状态'})[r.role]+'\n\n位置：'+r.section+' · '+r.time+'\n\n'+(r.quote?'引用：\n> '+r.quote.replace(/\n/g,'\n> ')+'\n\n':'')+r.text).join('\n\n---\n\n'),'文献问答记录.md','text/markdown;charset=utf-8');
  $('clear').onclick=()=>{if(busy){notice('请等本次回答完成后再清空。');return;}if(confirm('清空这篇报告的问答记录？建议先导出。')){records=[];save();render();notice('');}};
  $('import').onclick=()=>{if(!busy)$('file').click();};
  $('file').onchange=async()=>{try{const f=$('file').files[0];if(!f)return;if(f.size>8000000)throw new Error('文件过大');const data=JSON.parse(await f.text());if(!validRecords(data))throw new Error('记录格式不正确或属于另一篇报告');if(records.length&&!confirm('用导入记录替换本篇现有记录？'))return;records=data.records;$('question').value=typeof data.draft==='string'?data.draft.slice(0,6000):'';save();render();notice('记录已导入。');}catch(e){notice('导入失败：'+e.message);}finally{$('file').value='';}};
  render();connect();
})();
