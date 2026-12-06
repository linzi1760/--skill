#!/usr/bin/env python3
"""Check changed paths against an explicit change-scope manifest."""
from __future__ import annotations
import argparse, fnmatch, json, subprocess, sys
from pathlib import Path


def matches(path, patterns):
    return any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch('/'+path, p) for p in patterns)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base', required=True)
    ap.add_argument('--scope', required=True)
    ap.add_argument('--root', default='.')
    args=ap.parse_args(); root=Path(args.root).resolve(); scope=json.loads(Path(args.scope).read_text(encoding='utf-8'))
    p=subprocess.run(['git','diff','--name-only','--diff-filter=ACDMRTUXB',args.base,'--'],cwd=root,text=True,capture_output=True)
    if p.returncode: print(p.stderr,file=sys.stderr); return 2
    changed=set(x for x in p.stdout.splitlines() if x.strip())
    p2=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=root,text=True,capture_output=True)
    untracked=set(x for x in p2.stdout.splitlines() if x.strip()) if p2.returncode==0 else set()
    scope_path=Path(args.scope).resolve()
    try:
        scope_rel=scope_path.relative_to(root).as_posix()
    except ValueError:
        scope_rel=None
    # A newly-created, task-local scope file is control metadata, not a product
    # source change. A tracked edit to an existing scope file is still checked.
    if scope_rel and scope_rel in untracked:
        untracked.discard(scope_rel)
    changed.update(untracked)
    allowed=scope.get('allowed_paths',[]); forbidden=scope.get('forbidden_paths',[])
    approved={x.get('path'):x for x in scope.get('approved_dependencies',[]) if x.get('path') and x.get('reason') and x.get('approved_by') and x.get('approval_reference')}
    failures=[]
    for path in sorted(changed):
        if matches(path,forbidden):
            failures.append(f'FORBIDDEN PATH CHANGED: {path}')
        elif matches(path,allowed):
            continue
        elif path in approved:
            continue
        else:
            failures.append(f'OUT-OF-SCOPE PATH CHANGED WITHOUT APPROVAL: {path}')
    print(f'Change scope gate: base={args.base}; changed_paths={len(changed)}')
    if failures:
        print('\n'.join('FAIL: '+x for x in failures),file=sys.stderr)
        print('Result: BLOCKED. Do not silently revert or keep the change; explain the dependency and obtain approval.',file=sys.stderr)
        return 1
    print('Result: PASS for path scope. Semantic impact review and regression testing are still required.')
    return 0

if __name__=='__main__': raise SystemExit(main())
