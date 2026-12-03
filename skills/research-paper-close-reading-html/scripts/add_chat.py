#!/usr/bin/env python3
"""Add a portable reading/Q&A panel without changing the source report."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def augment(source):
    if 'id="research-reader-widget"' in source:
        raise ValueError('This report already contains the question panel; use the original report.')
    config = json.dumps({'documentId': hashlib.sha256(source.encode()).hexdigest()[:24]})
    script = (ROOT / 'assets/reader.js').read_text(encoding='utf-8')
    css = (ROOT / 'assets/reader.css').read_text(encoding='utf-8')
    injected = ('\n<!-- Research reading Q&A: self-contained, no external dependencies -->\n'
                '<div id="research-reader-widget"></div><script>\n'
                + 'window.RESEARCH_READER_CONFIG=' + config + ';\n'
                + 'window.RESEARCH_READER_CSS=' + json.dumps(css, ensure_ascii=False).replace('</', '<\\/') + ';\n'
                + script + '\n</script>\n')
    pos = source.lower().rfind('</body>')
    return source[:pos] + injected + source[pos:] if pos >= 0 else source + injected

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    if args.output.exists():
        p.error('Output exists; choose a new filename to preserve prior versions.')
    result = augment(args.source.read_text(encoding='utf-8'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result, encoding='utf-8')
    print(args.output.resolve())

if __name__ == '__main__':
    main()
