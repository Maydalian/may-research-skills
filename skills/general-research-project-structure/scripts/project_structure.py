"""Portable project initializer and read-only inspector, Python standard library."""
import argparse
from collections import Counter
from datetime import date
import json
import os
from pathlib import Path
import re

def initialize(root, name):
    root = Path(root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    for sub in ['Input', 'Output']:
        (root / sub).mkdir(exist_ok=True)
    progress = root / 'PROJECT_PROGRESS.md'
    created = False
    if not progress.exists():
        template = Path(__file__).resolve().parents[1] / 'assets/PROJECT_PROGRESS.template.md'
        content = template.read_text(encoding='utf-8').replace('{{PROJECT_NAME}}',name).replace('{{DATE}}',date.today().isoformat())
        with progress.open('x', encoding='utf-8') as stream:
            stream.write(content)
        created = True
    return {'root':str(root),'progress_created':created}

def inspect(root):
    root = Path(root).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    types, todos, files = Counter(), [], 0
    for folder, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {'.git','.codex','.agents'} and not (Path(folder)/d).is_symlink()]
        for name in names:
            p = Path(folder) / name
            if name.startswith('~$') or p.is_symlink():
                continue
            files += 1
            types[p.suffix.lower() or '[no extension]'] += 1
            if p.suffix.lower() == '.md':
                for i,line in enumerate(p.read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
                    match = re.match(r'^\s*-\s+\[ \]\s+(.+)', line)
                    if match:
                        todos.append({'file':p.relative_to(root).as_posix(),'line':i,'task':match[1]})
    return {'root':str(root),'input_exists':(root/'Input').is_dir(),'output_exists':(root/'Output').is_dir(),
            'progress_exists':(root/'PROJECT_PROGRESS.md').is_file(),'file_count':files,'file_types':dict(sorted(types.items())),
            'loose_output_files':[p.name for p in (root/'Output').iterdir() if p.is_file() and not p.name.startswith('~$')] if (root/'Output').is_dir() else [],'todos':todos}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['init','inspect'])
    parser.add_argument('--root',required=True)
    parser.add_argument('--name',default='Research project')
    args=parser.parse_args()
    print(json.dumps(initialize(args.root,args.name) if args.action=='init' else inspect(args.root),ensure_ascii=False,indent=2))
