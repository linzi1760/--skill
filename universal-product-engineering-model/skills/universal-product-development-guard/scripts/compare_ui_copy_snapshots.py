#!/usr/bin/env python3
"""Compare two runtime UI-copy snapshots and report added/removed visible strings."""
import argparse, json
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('before'); ap.add_argument('after'); args=ap.parse_args()
    a=json.loads(Path(args.before).read_text(encoding='utf-8')); b=json.loads(Path(args.after).read_text(encoding='utf-8'))
    old=set(a.get('visibleText',[])); new=set(b.get('visibleText',[]))
    old_counts=a.get('visibleTextCounts', {x:1 for x in old}); new_counts=b.get('visibleTextCounts', {x:1 for x in new})
    olda={(x.get('name'),x.get('value'),x.get('tag'),x.get('role')) for x in a.get('accessibleText',[])}
    newa={(x.get('name'),x.get('value'),x.get('tag'),x.get('role')) for x in b.get('accessibleText',[])}
    print('Added visible text:')
    for x in sorted(new-old): print('+',x)
    print('Removed visible text:')
    for x in sorted(old-new): print('-',x)
    print('Visible text occurrence changes:')
    for x in sorted(set(old_counts)|set(new_counts)):
        before, after = old_counts.get(x, 0), new_counts.get(x, 0)
        if before != after: print(f'{before} -> {after}: {x}')
    print('Added accessible text:')
    for x in sorted(newa-olda): print('+',x)
    print('Removed accessible text:')
    for x in sorted(olda-newa): print('-',x)
    print('Note: compare same route, data, state, locale and viewport; differences require human review.')
    return 0
if __name__=='__main__': raise SystemExit(main())
