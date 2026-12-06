#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, urllib.parse
ROOT=Path(__file__).resolve().parents[1]
errors=[]
# No build artifacts or internal historical source folder.
for p in ROOT.rglob('*'):
    if p.is_dir() and p.name == '__pycache__': errors.append(f'build artifact directory: {p.relative_to(ROOT)}')
    if p.is_file() and p.suffix in {'.pyc','.pyo'}: errors.append(f'compiled artifact: {p.relative_to(ROOT)}')
model=ROOT/'model'
reg=json.loads((model/'10-公开案例与证据'/'source_registry.json').read_text('utf-8'))['sources']
allowed={'SRC-08','SRC-09','SRC-10'}
if set(reg) != allowed: errors.append(f'public source set mismatch: {sorted(reg)}')
scan_roots=[model, ROOT/'skills'/'universal-product-development-guard'/'references', ROOT/'docs']
for scan_root in scan_roots:
    for p in scan_root.rglob('*.md'):
        text=p.read_text('utf-8')
        for forbidden in ['FlowKit','英英超市','海油财务','星季','AiSort','提示词优化器','Agent凭据中心','10-真实历史案例与证据']:
            if forbidden in text: errors.append(f'non-public source term {forbidden!r} in {p.relative_to(ROOT)}')
# Check local Markdown links across the public project.
for p in ROOT.rglob('*.md'):
    text=p.read_text('utf-8')
    for raw in re.findall(r'\]\(([^)]+\.md)(?:#[^)]+)?\)', text):
        if '://' in raw: continue
        target=urllib.parse.unquote(raw)
        if not (p.parent/target).resolve().exists():
            errors.append(f'broken Markdown link in {p.relative_to(ROOT)}: {raw}')
if not (ROOT/'skills/universal-product-development-guard/SKILL.md').exists(): errors.append('missing Skill entry')
if not (ROOT/'model/README.md').exists(): errors.append('missing model README')
if errors:
    print('FAIL')
    print('\n'.join(errors))
    sys.exit(1)
print('PASS: public release structure and source-scope checks')
