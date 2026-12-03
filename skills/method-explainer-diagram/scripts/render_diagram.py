"""Assemble native methodology SVG panels; export PNG with real text-bound checks."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import re
from pathlib import Path
import xml.etree.ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
INK, TEAL, SURFACE = '#173c51', '#147e8d', '#f0f7fa'
FONT = 'Microsoft YaHei, PingFang SC, Noto Sans CJK SC, Arial, sans-serif'


def node(parent, tag, text=None, **attrs):
    el = ET.SubElement(parent, '{'+NS+'}'+tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})
    if text is not None:
        el.text = str(text)
    return el


def txt(parent, x, y, value, size=29, color=INK, weight=400, anchor='start'):
    return node(parent, 'text', value, x=x, y=y, fill=color, font_size=size,
                font_weight=weight, text_anchor=anchor)


def box(parent, x, y, w, h, fill, stroke='none', radius=16):
    return node(parent, 'rect', x=x, y=y, width=w, height=h, rx=radius,
                fill=fill, stroke=stroke, stroke_width=2)


def wrap(value, width, size):
    """Conservative CJK-aware wrapping; browser measurements remain authoritative."""
    paragraphs = value if isinstance(value, list) else str(value).splitlines()
    result = []
    for para in paragraphs:
        current, used = '', 0.0
        for char in str(para):
            units = .34 if char.isspace() else .64 if ord(char) < 128 else 1.04
            if current and (used+units)*size > width:
                if char in '，。；：、！？）】》”' and len(current) > 1:
                    # Keep CJK closing punctuation with a preceding character.
                    carry = current[-1]
                    result.append(current[:-1].strip())
                    current = carry
                    used = .64 if ord(carry) < 128 else 1.04
                else:
                    result.append(current.strip())
                    current, used = '', 0.0
            current += char
            used += units
        if current.strip():
            result.append(current.strip())
    return result


def validate(spec, spec_dir):
    if not isinstance(spec.get('title'), str) or not spec['title'].strip():
        raise ValueError('A nonempty title is required.')
    stages = spec.get('stages')
    if not isinstance(stages, list) or not stages:
        raise ValueError('At least one stage is required.')
    if len(stages) > 15:
        raise ValueError('More than 15 stages: split the method into readable figures.')
    for i, stage in enumerate(stages, 1):
        for key in ['title', 'diagram', 'method', 'operations']:
            if not stage.get(key):
                raise ValueError(f'Stage {i}: missing {key}.')
        if not isinstance(stage['operations'], list) or not all(isinstance(x, str) and x.strip() for x in stage['operations']):
            raise ValueError(f'Stage {i}: operations must be a list of short actions.')
        source = (spec_dir/stage['diagram']).resolve()
        diagram = ET.parse(source).getroot()
        if diagram.tag.rsplit('}', 1)[-1] != 'svg' or not diagram.get('viewBox'):
            raise ValueError(f'Stage {i}: diagram must be an SVG with a viewBox.')
        stage['_source'] = source
        stage['_diagram'] = diagram


def prefix_ids(root, prefix):
    """Keep reusable marker/clip IDs independent when nesting source SVG panels."""
    mapping = {e.get('id'): prefix+e.get('id') for e in root.iter() if e.get('id')}
    for e in root.iter():
        if e.get('id'):
            e.set('id', mapping[e.get('id')])
        for k, v in list(e.attrib.items()):
            for old, new in mapping.items():
                v = v.replace('url(#'+old+')', 'url(#'+new+')')
                if k.rsplit('}', 1)[-1] == 'href' and v == '#'+old:
                    v = '#'+new
            e.set(k, v)


def make_svg(spec, spec_dir):
    validate(spec, spec_dir)
    count = len(spec['stages'])
    rows = math.ceil(count/5)
    cols = math.ceil(count/rows)
    margin, gap, card_w, diagram_h = 30, 35, 560, 540
    width = margin*2+cols*card_w+(cols-1)*gap
    for stage in spec['stages']:
        stage['_title'] = wrap(stage['title'], 438, 34)
        stage['_method'] = wrap(stage['method'], 508, 29)
        stage['_operations'] = wrap(' → '.join(stage['operations']), 508, 27)
        if len(stage['_title']) > 2 or len(stage['_method']) > 6 or len(stage['_operations']) > 2:
            raise ValueError(f'Too much text in stage "{stage["title"]}"; shorten its title, method, or operation flow.')
    method_n = max(len(s['_method']) for s in spec['stages'])
    ops_n = max(len(s['_operations']) for s in spec['stages'])
    title_n = max(len(s['_title']) for s in spec['stages'])
    header_h = 94+(title_n-1)*42
    method_h = 24+35+18+method_n*46+24
    operations_h = 20+32+14+ops_n*40+20
    card_h = header_h+diagram_h+method_h+operations_h
    main_title = wrap(spec['title'], width-110, 57)
    subtitles = wrap(spec.get('subtitle', ''), width-110, 33)
    top = 45+len(main_title)*75+(24+len(subtitles)*45 if subtitles else 0)+105
    bottom_y = top+rows*card_h+(rows-1)*70+30
    callout = spec.get('callout') or {}
    call_lines = []
    for value in callout.get('lines', []):
        call_lines.extend(wrap(value, width-126, 29))
    call_h = (95+len(call_lines)*46) if call_lines else 0
    takeaway = wrap(spec.get('takeaway', ''), width-126, 31)
    take_h = 30+len(takeaway)*45 if takeaway else 0
    foot = wrap(spec.get('footnote', '教学示意｜图中对象为原理图'), width-90, 23)
    height = bottom_y+call_h+(24 if call_h else 0)+take_h+40+len(foot)*32

    root = ET.Element('{'+NS+'}svg', {'width':str(width),'height':str(height),'viewBox':f'0 0 {width} {height}',
                      'style':f'font-family:{FONT}', 'role':'img','aria-label':spec['title']})
    node(root, 'title', spec['title'])
    box(root, 0, 0, width, height, '#ffffff', radius=0)
    y = 100
    for line in main_title:
        txt(root, width/2, y, line, 57, weight=700, anchor='middle')
        y += 75
    y += 5
    for line in subtitles:
        txt(root, width/2, y, line, 33, TEAL, anchor='middle')
        y += 45
    for group in spec.get('groups', []):
        start, end = int(group['start'])-1, int(group['end'])-1
        if start < 0 or end < start or end >= count or start//cols != end//cols:
            raise ValueError('Each group must cover valid consecutive stages on one row.')
        row = start//cols
        x1 = margin+(start%cols)*(card_w+gap)
        x2 = margin+(end%cols)*(card_w+gap)+card_w
        gy = top+row*(card_h+70)-22
        node(root, 'path', d=f'M{x1} {gy+14}V{gy}H{x2}V{gy+14}', fill='none',stroke=TEAL,stroke_width=3)
        txt(root, (x1+x2)/2, gy-16, group['label'], 31, TEAL, 700, 'middle')

    panels = []
    for i, stage in enumerate(spec['stages']):
        x = margin+(i%cols)*(card_w+gap)
        y = top+(i//cols)*(card_h+70)
        box(root, x, y, card_w, card_h, '#ffffff', '#cbe1eb')
        box(root, x, y, card_w, header_h, '#e5f4fb')
        node(root, 'circle', cx=x+49, cy=y+46, r=30, fill=INK)
        txt(root, x+49, y+59, i+1, 36, '#ffffff', 700, 'middle')
        for j, line in enumerate(stage['_title']):
            txt(root, x+94, y+59+j*42, line, 34, weight=700)
        diagram = stage['_diagram']
        prefix_ids(diagram, f'stage{i+1}-')
        diagram.set('x', str(x+20));diagram.set('y', str(y+header_h+16))
        diagram.set('width', str(card_w-40));diagram.set('height', str(diagram_h-32))
        diagram.set('preserveAspectRatio', 'xMidYMid meet')
        root.append(diagram)
        ey = y+header_h+diagram_h
        box(root, x+1, ey, card_w-2, method_h+operations_h, SURFACE)
        bounds = {'x':x+18,'y':ey+10,'right':x+card_w-16,'bottom':y+card_h-10}
        group = node(root, 'g', data_explanation_panel=i+1)
        txt(group, x+26, ey+48, '方法学解释', 29, TEAL, 700)
        for j, line in enumerate(stage['_method']):
            txt(group, x+26, ey+104+j*46, line, 29)
        oy = ey+method_h
        node(root, 'path', d=f'M{x+26} {oy}H{x+card_w-26}', fill='none',stroke='#cfdee5',stroke_width=2)
        txt(group, x+26, oy+44, '操作流程', 27, TEAL, 700)
        for j, line in enumerate(stage['_operations']):
            txt(group, x+26, oy+88+j*40, line, 27, weight=500)
        panels.append(bounds)
        if i%cols != cols-1 and i<count-1:
            ax, ay = x+card_w+6, y+header_h+diagram_h/2
            node(root, 'path', d=f'M{ax} {ay-12}L{ax+20} {ay}L{ax} {ay+12}Z', fill=TEAL)
    cy = bottom_y
    if call_lines:
        box(root, margin, cy, width-2*margin, call_h, SURFACE)
        txt(root, margin+30, cy+49, callout.get('title', '关键量说明'), 34, TEAL, 700)
        for j, line in enumerate(call_lines):
            txt(root, margin+30, cy+102+j*46, line, 29)
        cy += call_h+24
    if takeaway:
        box(root, margin, cy, width-2*margin, take_h, '#edf6ef')
        for j, line in enumerate(takeaway):
            txt(root, width/2, cy+44+j*45, line, 31, weight=700, anchor='middle')
        cy += take_h
    for j, line in enumerate(foot):
        txt(root, width-40, cy+40+j*32, line, 23, '#61777f', anchor='end')
    return ET.tostring(root, encoding='unicode'), width, height, panels


def render(svg_path, png_path, width, height, panels, channel=None, executable=None):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as err:
        raise RuntimeError('SVG saved; PNG export requires Python playwright plus a usable browser.') from err
    with sync_playwright() as p:
        options = {'headless':True}
        if executable:
            options['executable_path'] = executable
        elif channel or platform.system() == 'Windows':
            options['channel'] = channel or 'msedge'
        browser = p.chromium.launch(**options)
        try:
            page = browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
            errors = []
            page.on('pageerror', lambda e:errors.append(str(e)))
            page.goto(svg_path.as_uri(), wait_until='load')
            page.evaluate('document.fonts.ready')
            outer = page.locator('text').evaluate_all('(els)=>els.filter(e=>e.textContent.trim()).map(e=>{const b=e.getBoundingClientRect();return {text:e.textContent,x:b.x,y:b.y,right:b.right,bottom:b.bottom}})')
            bad = [b for b in outer if b['x'] < -.5 or b['y'] < -.5 or b['right'] > width+.5 or b['bottom'] > height+.5]
            for i, limits in enumerate(panels, 1):
                marks = page.locator(f'[data-explanation-panel="{i}"] text').evaluate_all('(els)=>els.map(e=>{const b=e.getBoundingClientRect();return {text:e.textContent,x:b.x,y:b.y,right:b.right,bottom:b.bottom}})')
                bad += [b for b in marks if b['x'] < limits['x'] or b['y'] < limits['y'] or b['right'] > limits['right'] or b['bottom'] > limits['bottom']]
            if errors or bad:
                raise RuntimeError('Layout/runtime check failed: '+json.dumps({'errors':errors,'text_bounds':bad},ensure_ascii=False))
            page.screenshot(path=str(png_path))
            return {'text_bounds_checked':len(outer),'out_of_bounds':0,'runtime_errors':errors}
        finally:
            browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--spec',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True,help='Output stem without extension')
    ap.add_argument('--channel')
    ap.add_argument('--browser-executable')
    ap.add_argument('--svg-only',action='store_true')
    ap.add_argument('--overwrite',action='store_true')
    args = ap.parse_args()
    spec_path = args.spec.resolve()
    spec = json.loads(spec_path.read_text(encoding='utf-8-sig'))
    output = args.out.resolve()
    svg_path, png_path, qa_path = [Path(str(output)+ext) for ext in ['.svg','.png','.qa.json']]
    for p in [svg_path,qa_path]+([] if args.svg_only else [png_path]):
        if p.exists() and not args.overwrite:
            raise FileExistsError(f'{p} exists; select a new version or explicitly --overwrite.')
    content,width,height,panels = make_svg(spec,spec_path.parent)
    output.parent.mkdir(parents=True,exist_ok=True)
    svg_path.write_text(content,encoding='utf-8')
    qa = {'dimensions_px':[width,height],'stages':len(spec['stages']),'spec_sha256':hashlib.sha256(spec_path.read_bytes()).hexdigest(),
          'sources':spec.get('sources',[]),'png_exported':False,'visual_review_required':True}
    if not args.svg_only:
        qa.update(render(svg_path,png_path,width,height,panels,args.channel,args.browser_executable))
        qa['png_exported'] = True
    qa_path.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'svg':str(svg_path),'png':str(png_path) if qa['png_exported'] else None,'qa':str(qa_path)},ensure_ascii=False))


if __name__ == '__main__':
    main()
