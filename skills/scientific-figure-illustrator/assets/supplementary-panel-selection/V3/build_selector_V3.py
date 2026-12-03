"""Build the approved supplementary-panel selector from a project-specific JSON.

python build_selector_V3.py manifest.json output_V1.html
Required: version (V1...), project_root, catalog_id, items.
Item: id (stable R001...), section, title, source, optional preview/note/status/locator.
Preview may be an image path or data:image URI. Source is always a real local file.
The builder does not decide scientific provenance, exclusions, or publication status.
"""
from pathlib import Path
import argparse,base64,hashlib,html,io,json,os,re
from PIL import Image

def build(config,output):
 root=Path(config['project_root']).resolve();output=Path(output).resolve()
 if output.exists():raise FileExistsError('Preserve existing versions: '+str(output))
 version=config['version'];assert re.fullmatch(r'V[1-9][0-9]*',version)
 assert config['catalog_id'] and config['items']
 esc=lambda s:html.escape(str(s),quote=True)
 def resolve(s):
  p=Path(s);return p if p.is_absolute() else root/p
 items=[];cards=[];ids=set();sections=[]
 for original in config['items']:
  x=dict(original);assert re.fullmatch(r'R\d{3,}',x['id']) and x['id'] not in ids;ids.add(x['id'])
  assert x['section'] and x['title'];x.setdefault('status','候选结果');assert x['status'] in ['候选结果','主图相关参考']
  x.setdefault('note','');x.setdefault('locator',None);source=resolve(x['source']);assert source.is_file(),source
  if x['section'] not in sections:sections.append(x['section'])
  preview=x.get('preview',str(source))
  if preview.startswith('data:image/'):uri=preview
  else:
   with Image.open(resolve(preview)) as original_image:
    original_image.load();im=original_image.convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);im=bg.convert('RGB');im.thumbnail((1100,1250),Image.Resampling.LANCZOS);buf=io.BytesIO();im.save(buf,format='WEBP',lossless=True,method=3);uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
  href=os.path.relpath(source,output.parent).replace('\\','/')
  if x['locator'] and x['locator'].startswith('page:'):href+='#page='+x['locator'].split(':')[1]
  key=' '.join(str(x.get(k,'')) for k in ['id','section','title','note','source']).lower()
  card=f'''<article class="card {'reference' if x['status']!='候选结果' else ''}" id="{x['id']}" data-id="{x['id']}" data-status="{esc(x['status'])}" data-search="{esc(key)}"><header><label><input class="pick" type="checkbox" value="{x['id']}"> {x['id']}</label> <span class="badge">{esc(x['status'])}</span><h3>{esc(x['title'])}</h3></header><button class="imageButton" title="放大查看" data-id="{x['id']}"><img loading="lazy" src="{esc(uri)}" alt="{esc(x['title'])}"></button><div class="meta"><p>{esc(x['note'])}</p><a href="{esc(href)}">打开来源{(' · '+esc(x['locator'])) if x['locator'] else ''}</a><details><summary>来源路径</summary>{esc(x['source'])}</details></div></article>'''
  cards.append((x['section'],card));items.append({k:v for k,v in x.items() if k!='preview'})
 candidates=sum(x['status']=='候选结果' for x in items)
 intro=config.get('intro','真实结果缩略图直接展示，按模块筛选、点击放大并勾选。')+f' 共{candidates}张候选视图，另有{len(items)-candidates}张主图相关参考（默认隐藏）。R编号仅供选择，不是正式论文面板编号。'
 excluded=config.get('excluded',[])
 exclusions=''
 if excluded:
  exclusions='<details><summary>本轮排除来源及原因</summary><table><tr><th>来源</th><th>原因</th></tr>'+''.join('<tr><td>'+esc(x['source'])+'</td><td>'+esc(x['reason'])+'</td></tr>' for x in excluded)+'</table></details>'
 values=dict(V=version,VERSION='Version '+version,INTRO=esc(intro),OPTIONS='<option value="">全部模块</option>'+''.join('<option>'+esc(s)+'</option>' for s in sections),MODULE_BUTTONS=''.join('<button class="jump" data-section="'+esc(s)+'">'+esc(s)+' · '+str(sum(x['section']==s for x in items))+'</button>' for s in sections),SECTIONS=''.join('<section data-section="'+esc(s)+'"><h2>'+esc(s)+'</h2><div class="grid">'+''.join(card for sec,card in cards if sec==s)+'</div></section>' for s in sections),EXCLUSIONS=exclusions,DATA_JSON=json.dumps(items,ensure_ascii=False).replace('</','<\/'),STORAGE_KEY='panel-selector-'+hashlib.sha256((str(root)+'|'+config['catalog_id']).encode()).hexdigest()[:24])
 template=Path(__file__).with_name('Panel_selector_V3.html').read_text('utf8')
 result=re.sub(r'\{\{([A-Z_]+)\}\}',lambda m:values[m[1]],template);assert '{{' not in result
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(result,'utf8')
 return dict(output=str(output),items=len(items),candidates=candidates,storage_key=values['STORAGE_KEY'])

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('manifest');parser.add_argument('output');args=parser.parse_args();print(json.dumps(build(json.loads(Path(args.manifest).read_text('utf-8-sig')),args.output),ensure_ascii=False))
