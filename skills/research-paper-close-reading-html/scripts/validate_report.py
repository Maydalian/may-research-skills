#!/usr/bin/env python3
"""Static reading-structure checks; source accuracy and browser/print QA remain manual."""
import argparse
import base64
from html.parser import HTMLParser
import json
from pathlib import Path

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}

class Node:
    def __init__(self, tag='', attrs=(), parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children, self.content = [], []

    def has(self, name):
        return name in (self.attrs.get('class') or '').split()

    def walk(self):
        for n in self.children:
            yield n
            yield from n.walk()

    def find(self, name):
        return [n for n in self.walk() if n.has(name)]

    def text(self):
        return ' '.join(self.content + [n.text() for n in self.children]).strip()

    def contains(self, node):
        while node:
            if node is self:
                return True
            node = node.parent
        return False

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Node('document')
        self.current = self.root
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.current)
        self.current.children.append(n)
        if tag not in VOID:
            self.current = n

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        n = self.current
        while n.parent:
            if n.tag == tag:
                self.current = n.parent
                return
            n = n.parent

    def handle_data(self, data):
        self.current.content.append(data)

def validate(source, expected_figures=None, expected_panels=None):
    root = Document(source).root
    errors = []
    figures = root.find('paper-figure')
    panels = []
    if not figures:
        errors.append('No .paper-figure reading units found.')
    if expected_figures is not None and len(figures) != expected_figures:
        errors.append(f'Figure count: expected {expected_figures}, found {len(figures)}.')
    for i, figure in enumerate(figures, 1):
        prefix = f'Figure {i}'
        left, right = figure.find('figure-art'), figure.find('figure-reading')
        for cls in ('thought', 'take', 'card'):
            nodes = figure.find(cls)
            if len(nodes) != 1 or not nodes[0].text():
                errors.append(f'{prefix}: requires one nonempty .{cls}.')
        if len(left) != 1 or len(right) != 1:
            errors.append(f'{prefix}: requires one .figure-art and one .figure-reading.')
            continue
        if not any(n.tag == 'img' for n in left[0].walk()):
            errors.append(f'{prefix}: no original figure image on left.')
        fp = figure.find('panel')
        panels.extend(fp)
        if not fp:
            errors.append(f'{prefix}: no .panel reading units.')
        for j, panel in enumerate(fp, 1):
            where = f'{prefix}, panel {j}'
            if not right[0].contains(panel):
                errors.append(f'{where}: panel must be in right column.')
            captions = panel.find('original-caption')
            if len(captions) != 1:
                errors.append(f'{where}: requires one panel-specific .original-caption.')
                continue
            caption = captions[0]
            if caption.tag != 'details' or 'open' in caption.attrs:
                errors.append(f'{where}: caption must be a closed-by-default details element.')
            if not any(n.tag == 'summary' and n.text() for n in caption.children):
                errors.append(f'{where}: missing caption label.')
            if not any(n.text() for n in caption.find('english')):
                errors.append(f'{where}: missing English source excerpt (.english).')
            explanations = [n for n in panel.children if n.tag == 'p' and n.text()]
            if not explanations:
                errors.append(f'{where}: missing Chinese explanation paragraph.')
            elif caption.parent is panel and panel.children.index(caption) < panel.children.index(explanations[-1]):
                errors.append(f'{where}: source caption must follow its explanation.')
        full = right[0].find('full-caption')
        if len(full) != 1 or full[0].tag != 'details' or not full[0].text():
            errors.append(f'{prefix}: preserve full caption/common notes in right .full-caption details.')
    if expected_panels is not None and len(panels) != expected_panels:
        errors.append(f'Panel count: expected {expected_panels}, found {len(panels)}.')
    nodes = list(root.walk())
    ids = [n.attrs['id'] for n in nodes if n.attrs.get('id')]
    if len(ids) != len(set(ids)):
        errors.append('Duplicate HTML IDs.')
    for n in nodes:
        href = n.attrs.get('href') or ''
        if href.startswith('#') and href[1:] not in ids:
            errors.append(f'Broken anchor: {href}.')
        if n.tag == 'script' and n.attrs.get('src'):
            errors.append('External script dependency; inline report scripts.')
        if n.tag == 'link' and 'stylesheet' in (n.attrs.get('rel') or ''):
            errors.append('External stylesheet dependency; inline report CSS.')
        if n.tag == 'img':
            src = n.attrs.get('src') or ''
            # Viewer image gets its source when an original figure is opened.
            if not src and n.attrs.get('id') in ('large-image', 'view-image'):
                continue
            try:
                if not src.startswith('data:image/') or ';base64,' not in src:
                    raise ValueError()
                raw = base64.b64decode(src.split(',',1)[1], validate=True)
                if not raw:
                    raise ValueError()
            except (ValueError, TypeError):
                errors.append('Missing or invalid embedded image; replace template placeholders with real figures.')
    if any('data-template' in n.attrs for n in nodes):
        errors.append('Template marker remains; complete content and remove data-template before delivery.')
    return {'passed':not errors, 'figures':len(figures), 'panels':len(panels), 'errors':errors,
            'scope':'Static structure only. Verify source-exact captions, image decoding, scrolling, responsive layout and printed page placement separately.'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('report', type=Path)
    p.add_argument('--expected-figures', type=int)
    p.add_argument('--expected-panels', type=int, help='Reading units; document coverage of shared-label source captions separately.')
    p.add_argument('--json', type=Path, help='Optional validation output path.')
    args = p.parse_args()
    result = validate(args.report.read_text(encoding='utf-8'), args.expected_figures, args.expected_panels)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    print(output)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(output, encoding='utf-8')
    raise SystemExit(0 if result['passed'] else 1)

if __name__ == '__main__':
    main()
