#!/usr/bin/env python3
"""Safely install the UPEM Guard Skill and its matching model into a project."""
from __future__ import annotations
import argparse, shutil, sys
from pathlib import Path


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',required=True,help='Target repository root')
    ap.add_argument('--target',choices=['codex','claude'],default='codex')
    ap.add_argument('--replace',action='store_true',help='Replace an existing installed copy after explicit confirmation')
    args=ap.parse_args()

    script=Path(__file__).resolve()
    source=script.parents[1]
    # Expected source layout: <upem-root>/skills/<skill>/scripts/install_skill.py
    if len(script.parents) < 4:
        print('Run this installer from the full UPEM repository checkout.',file=sys.stderr)
        return 2
    upem_root=script.parents[3]
    model_source=upem_root/'model'
    if not (model_source/'module_manifest.json').is_file():
        print(f'UPEM model directory is missing: {model_source}',file=sys.stderr)
        print('Run the installer from the complete UPEM repository, not from a copied Skill-only folder.',file=sys.stderr)
        return 2

    repo=Path(args.repo).resolve()
    if not repo.is_dir():
        print(f'Target repository does not exist: {repo}',file=sys.stderr)
        return 2

    parent='.agents/skills' if args.target=='codex' else '.claude/skills'
    dest=repo/parent/'universal-product-development-guard'
    temp=dest.with_name(dest.name+'.tmp')
    backup=dest.with_name(dest.name+'.backup')

    if dest.exists() and not args.replace:
        print(f'Already exists: {dest}. Inspect it first; use --replace only if you intend to replace it.',file=sys.stderr)
        return 1

    for path in (temp, backup):
        if path.exists():
            shutil.rmtree(path) if path.is_dir() else path.unlink()

    dest.parent.mkdir(parents=True,exist_ok=True)
    try:
        shutil.copytree(source,temp,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','*.pyc'))
        (temp/'references').mkdir(parents=True,exist_ok=True)
        shutil.copytree(model_source,temp/'references'/'model',ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','*.pyc'))
        if dest.exists():
            dest.rename(backup)
        temp.rename(dest)
        if backup.exists(): shutil.rmtree(backup)
    except Exception as exc:
        if temp.exists(): shutil.rmtree(temp,ignore_errors=True)
        if backup.exists() and not dest.exists(): backup.rename(dest)
        print(f'Installation failed; previous installation was preserved when possible: {exc}',file=sys.stderr)
        return 2

    print(f'Installed Skill to: {dest}')
    print(f'Installed matching UPEM model to: {dest / "references" / "model"}')
    print('Next: merge templates/AGENTS.md into the repository AGENTS.md; do not overwrite existing project rules.')
    print('For continuous enforcement, configure the project manifest, CODEOWNERS and required CI status checks separately.')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
