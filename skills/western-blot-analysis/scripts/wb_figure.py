"""Render analyzed WB data to review PNGs; export approved PNG pixels to TIFF.

Image plate + quantification, Python-only. No inference or image enhancement.
See ../references/render-input.md for configuration and the two-stage CLI.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import string
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba

plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','DejaVu Sans'],
 'font.size':8,'axes.labelsize':8,'axes.titlesize':9,'xtick.labelsize':8,'ytick.labelsize':8,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,
 'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white','figure.facecolor':'white'})
COLORS=['#A3ACB5','#CA8178','#74A2B6']

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def stars(p):
    if not np.isfinite(p) or not 0 <= p <= 1:
        raise ValueError('P must be finite in [0,1]')
    return '***' if p < .001 else '**' if p < .01 else '*' if p < .05 else 'ns'

def read_gray(path):
    a=np.asarray(Image.open(path))
    if a.ndim==3:
        if a.shape[2]!=3 or not (np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,0],a[:,:,2])):
            raise ValueError('Only native grayscale or identical RGB channels supported')
        a=a[:,:,0]
    if a.ndim!=2 or a.dtype.kind not in 'uif' or not np.isfinite(a).all():
        raise ValueError('Expected a finite native grayscale image')
    return a

def blot(fig,rect,protein,groups,letter,gap=6):
    a=read_gray(protein['image']); ax=fig.add_axes(rect); ax.set_axis_off()
    crops=protein['crops']; x0,x1,_,_=crops[0]; w=x1-x0; y=0
    for j,(xx0,xx1,y0,y1) in enumerate(crops):
        if (xx0,xx1)!=(x0,x1) or not (0<=x0<x1<=a.shape[1] and 0<=y0<y1<=a.shape[0]):
            raise ValueError('Crops must be in bounds and share consecutive horizontal lanes')
        h=y1-y0
        ax.imshow(a[y0:y1,x0:x1],cmap='gray',vmin=protein['display_range'][0],
          vmax=protein['display_range'][1],interpolation='nearest',
          extent=(0,w,y+h,y),aspect='equal')
        ax.text(-15,y+h/2,protein['id'] if j==0 else protein['control'],ha='right',va='center')
        y+=h+gap
    centers=np.asarray(protein['centers'])-x0
    lane_groups=np.asarray(protein['lane_groups'])
    if len(centers)!=len(lane_groups) or not np.all((centers>=0)&(centers<w)):
        raise ValueError('Invalid lane centers')
    for g in groups:
        idx=np.flatnonzero(lane_groups==g)
        if len(idx)==0 or not np.all(np.diff(idx)==1):
            raise ValueError('Template requires contiguous lanes for each group')
        cx=centers[idx]
        margin=min(25,w*.04)
        ax.plot([cx[0]-margin,cx[-1]+margin],[-14,-14],color='#242424',lw=.65)
        ax.text(cx.mean(),-29,g,ha='center',va='bottom')
    ax.set_xlim(-100,w+5); ax.set_ylim(y-gap+6,-60)
    if letter: ax.text(-100,-59,letter,fontsize=10,fontweight='bold',va='bottom')
    return ax

def box(ax,values,tests,protein,cfg,letter):
    groups=cfg['groups']; dd=values[values.protein==protein['id']]
    vals=[dd.loc[dd.group==g,'relative_expression'].to_numpy() for g in groups]
    colors=cfg.get('colors',COLORS)
    bp=ax.boxplot(vals,positions=np.arange(len(groups)),widths=.51,patch_artist=True,
      whis=(0,100),showfliers=False,medianprops=dict(color='#252525',lw=1.1),
      boxprops=dict(lw=.9),whiskerprops=dict(lw=.8),capprops=dict(lw=.8))
    for b,c in zip(bp['boxes'],colors): b.set_facecolor(to_rgba(c,.45)); b.set_edgecolor(c)
    for j,(v,c) in enumerate(zip(vals,colors)):
        offsets=np.linspace(-.075,.075,len(v)) if len(v)>1 else np.array([0.])
        ax.scatter(j+offsets,v,s=21,color=c,edgecolors='#303030',linewidths=.45,zorder=4)
    ax.axhline(1,lw=.6,color='#AAB2B8',ls=(0,(3,3)),zorder=0)
    # Shared range across the supplied proteins, without clipping any observation.
    peak=max(float(values.relative_expression.max()),1.)
    all_tests=[len(tests[tests.protein==p['id']]) for p in cfg['proteins']]
    max_tests=max(all_tests,default=0)
    ymax=peak*(1.08+.16*max(max_tests-1,0)+.14)
    ax.set(xlim=(-.5,len(groups)-.5),ylim=(0,ymax),xticks=np.arange(len(groups)),
      xticklabels=groups,ylabel=f"{protein['id']} / {protein['control']}\n(relative to {cfg['calibrator']})")
    ax.tick_params(direction='out',length=3)
    for k,(_,t) in enumerate(tests[tests.protein==protein['id']].iterrows()):
        x1,x2=sorted([groups.index(t.group_a),groups.index(t.group_b)])
        y=peak*(1.08+.16*k); hh=peak*.024
        ax.plot([x1,x1,x2,x2],[y,y+hh,y+hh,y],color='#252525',lw=.8,clip_on=False)
        ax.text((x1+x2)/2,y+peak*.026,stars(float(t[cfg['p_column']])),ha='center',va='bottom',fontsize=11)
    if letter: ax.text(-.23,1.035,letter,transform=ax.transAxes,fontweight='bold',fontsize=10)
    counts=[len(v) for v in vals]
    ntext=f'n = {counts[0]} / group' if len(set(counts))==1 else 'n = '+', '.join(map(str,counts))
    ax.text(.98,.065,ntext,transform=ax.transAxes,ha='right',va='bottom',fontsize=7,color='#555555')

def save_png(fig,path):
    fig.canvas.draw(); renderer=fig.canvas.get_renderer(); bad=[]
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text():
            b=t.get_window_extent(renderer)
            if b.x0<-1 or b.y0<-1 or b.x1>fig.bbox.width+1 or b.y1>fig.bbox.height+1:
                bad.append(t.get_text())
    if bad: raise ValueError(f'Text outside canvas: {path.name}: {bad}')
    fig.savefig(path,dpi=600,facecolor='white'); plt.close(fig)
    with Image.open(path) as im:
        return {'path':str(path.resolve()),'sha256':digest(path),'pixels':list(im.size),
          'dpi':list(im.info['dpi']),'width_mm':im.width/600*25.4}

def render(config,values_path,tests_path,out,prefix):
    config=Path(config).resolve(); cfg=json.loads(config.read_text(encoding='utf-8'))
    values_path=Path(values_path).resolve(); tests_path=Path(tests_path).resolve()
    values=pd.read_csv(values_path); tests=pd.read_csv(tests_path)
    out=Path(out).resolve(); out.mkdir(parents=True,exist_ok=True)
    if not re.fullmatch(r'[A-Za-z0-9_-]+',prefix): raise ValueError('Unsafe filename prefix')
    if not 1<=len(cfg['proteins'])<=2 or not 2<=len(cfg['groups'])<=3:
        raise ValueError('This layout supports 1–2 proteins, 2–3 groups')
    if not np.isfinite(values.relative_expression).all() or (values.relative_expression<0).any():
        raise ValueError('Expected finite nonnegative analyzed relative expression')
    if set(values.protein)!=set(p['id'] for p in cfg['proteins']): raise ValueError('Protein mismatch')
    if set(values.group)!=set(cfg['groups']): raise ValueError('Group mismatch')
    if not set(tests.protein)<=set(values.protein): raise ValueError('Unknown protein in tests')
    for p in cfg['proteins']:
        if not re.fullmatch(r'[A-Za-z0-9_-]+',p['id']): raise ValueError('Unsafe protein filename')
        p['image']=str((config.parent/Path(p['image'])).resolve())
        dd=values[values.protein==p['id']].sort_values('lane')
        if dd.lane.duplicated().any() or list(dd.group)!=p['lane_groups']:
            raise ValueError('Plot rows do not match the lane map')
        if len(p['crops'])!=2: raise ValueError('Exactly target and reference crops required')
        if not np.isclose(dd.loc[dd.group==cfg['calibrator'],'relative_expression'].mean(),1):
            raise ValueError('Calibration-group mean is not 1')
        for _,t in tests[tests.protein==p['id']].iterrows():
            if t.group_a==t.group_b: raise ValueError('Self comparison')
            stars(float(t[cfg['p_column']]))
            for suffix in ('a','b'):
                g=t['group_'+suffix]
                if g not in cfg['groups'] or int(t['n_'+suffix])!=sum(dd.group==g):
                    raise ValueError('Statistical n/group differs from plotted observations')
    source_paths=[config,values_path,tests_path]+[Path(p['image']) for p in cfg['proteins']]
    manifest={'status':'PNG review master; publication authorization not inferred',
      'source_hashes':{str(p):digest(p) for p in source_paths},'figures':[],
      'gap_source_units':cfg.get('gap',6),'star_rule':'ns >=.05; * <.05; ** <.01; *** <.001; exact adjusted P',
      'p_column':cfg['p_column'],'statistical_family':cfg['statistical_family'],
      'annotations':[dict(protein=t.protein,group_a=t.group_a,group_b=t.group_b,
                         p=float(t[cfg['p_column']]),symbol=stars(float(t[cfg['p_column']])))
                     for _,t in tests.iterrows()]}
    def save(fig,name): manifest['figures'].append(save_png(fig,out/f'{prefix}_{name}.png'))
    def footer(fig):
        fig.text(.5,.045,cfg.get('footer',''),ha='center',va='center',fontsize=6.5,color='#555555')
    for p in cfg['proteins']:
        fig=plt.figure(figsize=(89/25.4,4.4))
        blot(fig,[.015,.67,.97,.29],p,cfg['groups'],'a',cfg.get('gap',6))
        box(fig.add_axes([.22,.17,.72,.43]),values,tests,p,cfg,'b'); footer(fig)
        save(fig,p['id']+'_result')
        fig=plt.figure(figsize=(89/25.4,1.6))
        blot(fig,[.015,.06,.97,.90],p,cfg['groups'],'',cfg.get('gap',6))
        save(fig,p['id']+'_bands')
        fig=plt.figure(figsize=(89/25.4,3.25))
        box(fig.add_axes([.22,.22,.72,.67]),values,tests,p,cfg,''); footer(fig)
        save(fig,p['id']+'_boxplot')
    if len(cfg['proteins'])==2:
        fig=plt.figure(figsize=(183/25.4,5.1))
        for j,p in enumerate(cfg['proteins']):
            blot(fig,[.035+.505*j,.66,.455,.31],p,cfg['groups'],string.ascii_lowercase[j],cfg.get('gap',6))
            box(fig.add_axes([.11+.5*j,.16,.34,.45]),values,tests,p,cfg,string.ascii_lowercase[j+2])
        footer(fig); save(fig,'blot_boxplot')
        fig=plt.figure(figsize=(183/25.4,2.4))
        for j,p in enumerate(cfg['proteins']):
            blot(fig,[.03+.51*j,.15,.46,.77],p,cfg['groups'],string.ascii_lowercase[j],cfg.get('gap',6))
        fig.text(.5,.05,'Continuous lanes; matched target and loading control; separate horizontal crops.',ha='center',fontsize=7,color='#555555')
        save(fig,'bands')
        fig=plt.figure(figsize=(183/25.4,3.25))
        for j,p in enumerate(cfg['proteins']):
            box(fig.add_axes([.11+.5*j,.20,.34,.69]),values,tests,p,cfg,string.ascii_lowercase[j])
        footer(fig); save(fig,'boxplot')
    for p,h in manifest['source_hashes'].items():
        if digest(p)!=h: raise ValueError('Source changed during rendering')
    return manifest

def export_tiffs(manifest_path,approval_note,individual_only=True):
    if not approval_note.strip(): raise ValueError('Record actual user export authorization')
    manifest_path=Path(manifest_path).resolve()
    m=json.loads(manifest_path.read_text(encoding='utf-8')); records=[]
    for p,h in m['source_hashes'].items():
        if digest(p)!=h: raise ValueError('Data/config changed after PNG review; review again')
    # Preflight all review images before creating any submission file.
    for f in m['figures']:
        if digest(f['path'])!=f['sha256']: raise ValueError('PNG changed after review')
    for f in m['figures']:
        path=Path(f['path'])
        if individual_only and f['width_mm']>100: continue
        with Image.open(path) as im:
            rgb=im.convert('RGB'); dest=path.with_suffix('.tiff')
            rgb.save(dest,format='TIFF',compression='tiff_lzw',dpi=(600,600))
            with Image.open(dest) as check:
                if check.mode!='RGB' or check.n_frames!=1 or check.tag_v2[259]!=5:
                    raise ValueError('TIFF mode/frame/compression mismatch')
                if not np.allclose(check.info['dpi'],[600,600]) or not np.array_equal(np.asarray(check),np.asarray(rgb)):
                    raise ValueError('TIFF differs from reviewed PNG pixels')
                records.append({'path':str(dest),'sha256':digest(dest),'pixels':list(check.size),
                  'dpi':[float(v) for v in check.info['dpi']],'mode':check.mode,'compression':'LZW','pixel_equal_to_png':True})
    result={'approval_note':approval_note,'review_manifest':str(manifest_path),
      'review_manifest_sha256':digest(manifest_path),'exports':records}
    target=manifest_path.with_name(manifest_path.stem+'_tiff.json')
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('render')
    for key in ('config','values','tests','out','prefix','manifest'): p.add_argument('--'+key,required=True)
    p=sub.add_parser('export'); p.add_argument('--manifest',required=True)
    p.add_argument('--approval-note',required=True); p.add_argument('--all-figures',action='store_true')
    a=parser.parse_args()
    if a.command=='render':
        m=render(a.config,a.values,a.tests,a.out,a.prefix)
        Path(a.manifest).parent.mkdir(parents=True,exist_ok=True)
        Path(a.manifest).write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'pngs':len(m['figures']),'manifest':a.manifest}))
    else:
        m=export_tiffs(a.manifest,a.approval_note,not a.all_figures)
        print(json.dumps({'tiffs':len(m['exports']),'pixel_identity':True}))

if __name__=='__main__': main()
