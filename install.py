#!/usr/bin/env python3
"""Offline skill copier, Python 3.10+. Never installs runtime dependencies."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

def linked(path):
    if not path.exists() and not path.is_symlink():
        return False
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0))

def default_dest(client):
    if client == 'codex':
        return Path.home() / '.agents/skills'
    if client == 'claude-code':
        return Path.home() / '.claude/skills'
    if client == 'codex-legacy':
        return Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))) / 'skills'
    raise ValueError('Choose --client or explicitly supply --dest.')

def install(names, dest, update=False, dry_run=False):
    source = ROOT / 'skills'
    dest = Path(dest).expanduser().absolute()
    if linked(dest):
        raise ValueError('Destination must not be a symlink or junction.')
    dest = dest.resolve()
    if dest == ROOT or ROOT in dest.parents or dest in ROOT.parents:
        raise ValueError('Destination must be separate from the downloaded repository.')
    if dest.exists() and not dest.is_dir():
        raise ValueError('Destination is not a directory.')
    names = list(dict.fromkeys(names))
    for name in names:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
            raise ValueError('Invalid skill name: ' + name)
        folder = source / name
        if not (folder / 'SKILL.md').is_file():
            raise ValueError('Missing SKILL.md: ' + name)
        if linked(folder) or any(linked(p) for p in folder.rglob('*')):
            raise ValueError('Source contains a link: ' + name)
        target = dest / name
        if linked(target) or (target.exists() and not target.is_dir()):
            raise ValueError('Existing target is not a regular directory: ' + name)
        if target.exists() and any(linked(p) for p in target.rglob('*')):
            raise ValueError('Existing skill contains links; review manually: ' + name)
        if target.exists() and not update:
            raise FileExistsError(name + ' already exists; use --update to preserve a backup and replace it.')
    result = {'destination': str(dest), 'skills': names, 'dry_run': dry_run, 'backup': None}
    if dry_run:
        return result
    dest.mkdir(parents=True, exist_ok=True)
    # Stage every complete copy before replacing any installed skill.
    with tempfile.TemporaryDirectory(prefix='.skills-stage-', dir=dest.parent) as temp:
        stage = Path(temp)
        for name in names:
            shutil.copytree(source / name, stage / name, ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        existing = [n for n in names if (dest / n).exists()]
        backup = None
        if existing:
            backup_root = dest.parent / (dest.name + '-backups')
            if linked(backup_root):
                raise ValueError('Backup location must not be a link.')
            backup_root.mkdir(exist_ok=True)
            numbers = [int(p.name[1:]) for p in backup_root.iterdir() if re.fullmatch(r'V[1-9][0-9]*', p.name)]
            backup = backup_root / ('V' + str(max(numbers, default=0) + 1))
            backup.mkdir()
            result['backup'] = str(backup)
        moved, installed = [], []
        try:
            for name in names:
                target = dest / name
                if target.exists():
                    target.rename(backup / name)
                    moved.append(name)
                (stage / name).rename(target)
                installed.append(name)
        except BaseException:
            # Only move paths this invocation created; restore every old target.
            for name in reversed(installed):
                (dest / name).rename(stage / name)
            for name in reversed(moved):
                (backup / name).rename(dest / name)
            raise
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true', help='List available skills; no file changes.')
    parser.add_argument('--client', choices=['codex','claude-code','codex-legacy'])
    parser.add_argument('--dest', help='Explicit skill directory for other compatible clients; overrides --client.')
    parser.add_argument('--skill', action='append', default=[], help='Skill folder name; repeat to select several.')
    parser.add_argument('--module', action='append', default=[], help='literature, analysis, figures, writing, projects')
    parser.add_argument('--all', action='store_true', help='Explicitly select all skills in the catalog.')
    parser.add_argument('--dry-run', action='store_true', help='Validate and display target without writing.')
    parser.add_argument('--update', action='store_true', help='Move previous skills to a new V-numbered backup first.')
    args = parser.parse_args(argv)
    catalog = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))
    if args.list:
        for x in catalog['skills']:
            print(x['module'] + '\t' + x['name'] + '\t' + x['title'])
        return 0
    known = {x['name'] for x in catalog['skills']}
    if set(args.skill) - known or set(args.module) - set(catalog['modules']):
        parser.error('Unknown skill or module. Use --list.')
    names = [x['name'] for x in catalog['skills'] if args.all or x['name'] in args.skill or x['module'] in args.module]
    if not names:
        parser.error('Choose --skill NAME, --module NAME, or --all. Nothing is installed by default.')
    try:
        result = install(names, args.dest if args.dest else default_dest(args.client), args.update, args.dry_run)
    except (ValueError, OSError) as exc:
        print('Installation stopped: ' + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    sys.exit(main())
