"""Portable workspace initialization, audit and reversible file migration (stdlib only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path, PurePosixPath

ROLES = {'Reports', 'Scripts', 'Tables', 'SourceData', 'Figures', 'Presentations',
         'Manuscript', 'Videos', 'Prompts', 'References', 'Assets', 'QA', 'Previews',
         'Json', 'Logs', 'Results', 'Process', 'Environment', 'Cache', 'Packages', 'History', 'Final'}
OPAQUE = {'Environment', 'Cache', 'References', 'Assets', 'Results', 'Process', 'Packages', 'History'}
ALIASES = {'scripts': 'Scripts', 'figures': 'Figures', 'qa': 'QA', 'source_data': 'SourceData',
           'final': 'Final', 'Review': 'QA', 'md报告文件': 'Reports', '历史报告': 'Reports/History',
           'Archive': 'History', 'ExampleData': 'SourceData/Examples',
           'SourceMedia': 'Assets/SourceMedia', 'SourceAssets': 'Assets/SourceAssets',
           'Source_views': 'Assets/Source_views'}
ALIASES.update({role.lower(): role for role in ROLES})
INTERNAL = {'.git', '.codex', '.agents', 'node_modules', '__pycache__'}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, path)


def safe(root, rel):
    if not isinstance(rel, str) or not rel or '\\' in rel:
        raise ValueError('Use a nonempty workspace-relative / path: ' + str(rel))
    parts = PurePosixPath(rel)
    if parts.is_absolute() or any(x in ('..', '.') for x in parts.parts) or ':' in rel:
        raise ValueError('Unsafe path: ' + rel)
    p = root.joinpath(*parts.parts)
    p.resolve().relative_to(root.resolve())
    for parent in [p, *p.parents]:
        if parent == root.parent:
            break
        if parent.is_symlink() or (hasattr(parent, 'is_junction') and parent.is_junction()):
            raise ValueError('Symbolic link/junction in path: ' + rel)
        if parent == root:
            break
    return p


def init(root, name):
    root.mkdir(parents=True, exist_ok=True)
    for d in ['Input', 'Output']:
        (root / d).mkdir(exist_ok=True)
    template = Path(__file__).resolve().parents[1] / 'assets/PROJECT_PROGRESS.template.md'
    progress = template.read_text(encoding='utf-8').replace('{{DATE}}', date.today().isoformat()).replace('{{NAME}}', name)
    structure = ('# 工作区目录规则\n\nInput/<主题>/[子任务或批次]/原始文件；'
                 'Output/<主题>/[子任务或批次]/<用途>/生成文件。\n\n'
                 'Input内容保持不变；目录按实际需要创建；用途目录大小写一致。'
                 '报告放Reports，代码放Scripts，统计表放Tables，衍生数据放SourceData，'
                 '图放Figures，检查截图放QA，元数据放Json。\n\n'
                 '当前状态、成果入口与待办见PROJECT_PROGRESS.md；历史日志仅追加。'
                 '存在多个主题时在管理主题的Json/workspace_index.json登记实际路径和别名。\n')
    created = []
    for filename, text in [('PROJECT_PROGRESS.md', progress), ('PROJECT_STRUCTURE.md', structure)]:
        p = root / filename
        if not p.exists():
            p.write_text(text, encoding='utf-8')
            created.append(filename)
    return {'created': created, 'root': str(root)}


def audit(root):
    findings, files, empty, opaque, links = [], [], [], [], []
    for base, dirs, names in os.walk(root, followlinks=False):
        p = Path(base)
        rel = p.relative_to(root)
        if p != root and (p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction())):
            dirs[:] = []
            links.append(rel.as_posix())
            continue
        dirs[:] = [d for d in dirs if d not in INTERNAL]
        for d in list(dirs):
            q = p / d
            if q.is_symlink() or (hasattr(q, 'is_junction') and q.is_junction()):
                links.append(q.relative_to(root).as_posix())
                dirs.remove(d)
            elif d in OPAQUE or d.startswith(('chrome_profile', 'edge_profile')):
                opaque.append(q.relative_to(root).as_posix())
                dirs.remove(d)
        if not dirs and not names and not any(p.iterdir()):
            empty.append(rel.as_posix())
        for d in dirs:
            if len(rel.parts) >= 2 and rel.parts[0] == 'Output' and d in ALIASES:
                findings.append({'kind': 'directory_alias', 'path': (rel / d).as_posix(), 'target_name': ALIASES[d]})
            if re.fullmatch(r'\d{4}\.\d{1,2}\.\d{1,2}', d):
                findings.append({'kind': 'date_batch', 'path': (rel / d).as_posix()})
        for n in names:
            q = p / n
            if q.is_symlink() or not q.is_file():
                links.append(q.relative_to(root).as_posix())
                continue
            rp = q.relative_to(root)
            if n.startswith('~$'):
                findings.append({'kind': 'office_lock_ignored', 'path': rp.as_posix()})
                continue
            files.append({'path': rp.as_posix(), 'size': q.stat().st_size})
            if rp.parts[0] == 'Output' and not any(x in ROLES or x in ALIASES for x in rp.parts[2:-1]):
                findings.append({'kind': 'loose_task_file', 'path': rp.as_posix()})
            if 'Json' in rp.parts[2:-1] and q.suffix.lower() not in {'.json', '.geojson'}:
                findings.append({'kind': 'non_metadata_in_json', 'path': rp.as_posix()})
    top = {name: sorted(p.name for p in (root / name).iterdir() if p.is_dir())
           if (root / name).is_dir() else [] for name in ('Input', 'Output')}
    return {'root': str(root), 'scanned_files': len(files), 'scanned_bytes': sum(x['size'] for x in files),
            'topics': top, 'findings': findings, 'empty_dirs': empty,
            'native_structure_preserved': opaque, 'symlinks_not_followed': links, 'files': files}


def prepare(root, plan):
    if plan.get('schema_version') != 1:
        raise ValueError('Unsupported plan schema_version')
    records = {}
    for m in plan.get('moves', []):
        src, dst = m['source'], m['target']
        if src in records:
            raise ValueError('Repeated move source: ' + src)
        records[src] = {'source': src, 'target': dst, 'before_sha256': m['sha256']}
    for e in plan.get('edits', []):
        src = e['path']
        if PurePosixPath(src).parts[0].casefold() == 'input':
            raise ValueError('Editing Input is forbidden: ' + src)
        rec = records.setdefault(src, {'source': src, 'target': src, 'before_sha256': e['sha256']})
        if 'text' in rec or rec['before_sha256'] != e['sha256']:
            raise ValueError('Conflicting edits: ' + src)
        rec['text'] = e['text']
    seen = set()
    for rec in records.values():
        src, dst = safe(root, rec['source']), safe(root, rec['target'])
        if not src.is_file() or src.name.startswith('~$'):
            raise ValueError('Source not a movable regular file: ' + str(src))
        if sha(src) != rec['before_sha256']:
            raise ValueError('Source changed since planning: ' + rec['source'])
        key = str(dst).casefold()
        if key in seen:
            raise ValueError('Multiple sources target one path: ' + rec['target'])
        seen.add(key)
        if dst.exists() and not os.path.samefile(src, dst):
            raise ValueError('Target already exists: ' + rec['target'])
        if rec['source'].split('/')[0] == 'Input' and rec['target'].split('/')[0] != 'Input':
            raise ValueError('Input must stay under Input')
        if rec['target'].split('/')[0] == 'Input' and rec['source'].split('/')[0] != 'Input':
            raise ValueError('Generated files cannot become original inputs')
        rec['after_sha256'] = hashlib.sha256(rec['text'].encode('utf-8')).hexdigest() if 'text' in rec else rec['before_sha256']
    return list(records.values())


def clean_parents(root, paths):
    candidates = set()
    for rel in paths:
        p = safe(root, rel).parent
        while p != root and p.name not in ('Input', 'Output'):
            candidates.add(p)
            p = p.parent
    for p in sorted(candidates, key=lambda x: len(x.parts), reverse=True):
        try:
            if p.is_dir() and not any(p.iterdir()):
                p.rmdir()
        except FileNotFoundError:
            pass


def rollback(root, journal_path):
    data = json.loads(journal_path.read_text(encoding='utf-8'))
    if data.get('state') == 'rolled_back':
        return {'state': 'already_rolled_back'}
    if Path(data['root']).resolve() != root.resolve():
        raise ValueError('Journal belongs to another workspace')
    available = []
    for rec in data['records']:
        candidates = [safe(root, rec[k]) for k in ('target', 'staged', 'source')]
        found = next((p for p in candidates if p.is_file()), None)
        if found is None or sha(found) not in {rec['before_sha256'], rec['after_sha256']}:
            raise ValueError('Cannot rollback; missing or subsequently changed: ' + rec['target'])
        source = safe(root, rec['source'])
        if source.exists() and not os.path.samefile(source, found):
            raise ValueError('Rollback source collision: ' + rec['source'])
        if 'backup' in rec and sha(safe(root, rec['backup'])) != rec['before_sha256']:
            raise ValueError('Backup hash mismatch: ' + rec['source'])
        available.append((rec, found))
    # First stage every file; removes case-only directory-name obstacles.
    for rec, found in available:
        staged = safe(root, rec['staged'])
        staged.parent.mkdir(parents=True, exist_ok=True)
        if found != staged:
            os.replace(found, staged)
    clean_parents(root, [x['target'] for x in data['records']])
    for rec in data['records']:
        src, staged = safe(root, rec['source']), safe(root, rec['staged'])
        src.parent.mkdir(parents=True, exist_ok=True)
        os.replace(staged, src)
        if 'backup' in rec:
            shutil.copy2(safe(root, rec['backup']), src)
        if sha(src) != rec['before_sha256']:
            raise ValueError('Restored hash mismatch: ' + rec['source'])
    data['state'] = 'rolled_back'
    write_json(journal_path, data)
    return {'state': 'rolled_back', 'files': len(data['records'])}


def migrate(root, plan, apply, record_dir):
    records = prepare(root, plan)
    if not apply:
        return {'state': 'dry_run', 'files': len(records), 'moves': len(plan.get('moves', [])), 'edits': len(plan.get('edits', []))}
    if record_dir is None:
        raise ValueError('--record-dir required with --apply')
    rec_rel = record_dir.resolve().relative_to(root.resolve()).as_posix()
    record_dir = safe(root, rec_rel)
    if PurePosixPath(rec_rel).parts[0] != 'Output' or record_dir.exists():
        raise ValueError('Use a new record directory inside Output')
    for rec in records:
        if any(Path(rec[k]).is_relative_to(Path(rec_rel)) for k in ('source', 'target')):
            raise ValueError('Record directory overlaps migration')
    record_dir.mkdir(parents=True)
    for i, rec in enumerate(records):
        rec['staged'] = (Path(rec_rel) / 'Staging' / f'{i:06d}').as_posix()
        if 'text' in rec:
            rec['backup'] = (Path(rec_rel) / 'Backups' / f'{i:06d}.bin').as_posix()
            backup = safe(root, rec['backup'])
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(safe(root, rec['source']), backup)
    data = {'schema_version': 1, 'root': str(root), 'state': 'prepared',
            'records': [{k: v for k, v in rec.items() if k != 'text'} for rec in records]}
    journal = record_dir / 'journal.json'
    write_json(journal, data)
    try:
        for rec in records:
            staged = safe(root, rec['staged'])
            staged.parent.mkdir(parents=True, exist_ok=True)
            os.replace(safe(root, rec['source']), staged)
        data['state'] = 'staged'
        write_json(journal, data)
        # Empty descendants can prevent Windows from changing a parent's case.
        for rec in records:
            p = safe(root, rec['source']).parent
            if p.exists() and p != root and p.name not in ('Input', 'Output'):
                for base, dirs, fs in os.walk(p, topdown=False, followlinks=False):
                    q = Path(base)
                    q.resolve().relative_to(root)
                    if not q.is_symlink() and not (hasattr(q, 'is_junction') and q.is_junction()) and not any(q.iterdir()):
                        q.rmdir()
        clean_parents(root, [r['source'] for r in records])
        for rec in records:
            dst = safe(root, rec['target'])
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                raise ValueError('Target appeared during migration: ' + rec['target'])
            os.replace(safe(root, rec['staged']), dst)
            if 'text' in rec:
                dst.write_bytes(rec['text'].encode('utf-8'))
            if sha(dst) != rec['after_sha256']:
                raise ValueError('Destination hash mismatch: ' + rec['target'])
        data['state'] = 'complete'
        write_json(journal, data)
    except Exception:
        rollback(root, journal)
        raise
    clean_parents(root, [r['staged'] for r in records])
    return {'state': 'complete', 'files': len(records), 'journal': str(journal)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    for command in ('init', 'audit', 'migrate', 'rollback'):
        p = subs.add_parser(command)
        p.add_argument('--root', required=True, type=Path)
        if command == 'init':
            p.add_argument('--name', default='临时多功能工作区')
        elif command == 'audit':
            p.add_argument('--json', type=Path)
        elif command == 'migrate':
            p.add_argument('--plan', required=True, type=Path)
            p.add_argument('--apply', action='store_true')
            p.add_argument('--record-dir', type=Path)
        else:
            p.add_argument('--journal', required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command != 'init' and not root.is_dir():
        raise ValueError('Workspace does not exist')
    if args.command == 'init':
        result = init(root, args.name)
    elif args.command == 'audit':
        result = audit(root)
        if args.json:
            write_json(args.json, result)
        result = {k: v for k, v in result.items() if k != 'files'}
    elif args.command == 'migrate':
        result = migrate(root, json.loads(args.plan.read_text(encoding='utf-8-sig')), args.apply, args.record_dir)
    else:
        result = rollback(root, args.journal.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        sys.exit(1)
