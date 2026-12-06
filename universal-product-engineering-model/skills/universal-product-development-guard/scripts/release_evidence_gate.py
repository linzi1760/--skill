#!/usr/bin/env python3
"""Validate that release claims are supported by version-bound evidence."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

VALID={'passed','failed','partial','not_run','blocked','not_applicable'}
REQUIRED={'unit','integration','browser','device','security','business_acceptance'}

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--manifest',required=True); ap.add_argument('--allow-candidate',action='store_true')
    args=ap.parse_args(); d=json.loads(Path(args.manifest).read_text(encoding='utf-8')); errors=[]
    if d.get('schema_version')!='1.0': errors.append('schema_version must be 1.0')
    src=str(d.get('source_commit','')); tested=str(d.get('tested_commit',''))
    if not src or src.startswith('REPLACE_'): errors.append('source_commit is missing')
    if not tested or tested.startswith('REPLACE_'): errors.append('tested_commit is missing')
    if src and tested and src!=tested: errors.append('tested_commit differs from source_commit')
    checks=d.get('checks',{})
    for name in sorted(REQUIRED):
        item=checks.get(name)
        if not isinstance(item,dict): errors.append(f'missing check {name}'); continue
        status=item.get('status')
        if status not in VALID: errors.append(f'{name}: invalid status {status!r}')
        if status=='not_applicable' and not str(item.get('reason','')).strip(): errors.append(f'{name}: not_applicable requires reason')
        if status=='passed' and not str(item.get('evidence','')).strip(): errors.append(f'{name}: passed requires evidence path/reference')
    claim=d.get('release_claim','candidate')
    if claim not in {'candidate','release_ready','released','business_validated'}: errors.append('release_claim must be candidate/release_ready/released/business_validated')
    if claim in {'release_ready','released','business_validated'}:
        for name,item in checks.items():
            if item.get('status') not in {'passed','not_applicable'}:
                errors.append(f'{claim} claim blocked: {name} status is {item.get("status")}')
        if not str(d.get('delivery_entrypoint','')).strip(): errors.append('release claim requires delivery_entrypoint')
        sha=str(d.get('artifact_sha256',''))
        if not re.fullmatch(r'[0-9a-fA-F]{64}',sha): errors.append('release claim requires a 64-character artifact_sha256')
    if claim=='business_validated' and checks.get('business_acceptance',{}).get('status')!='passed':
        errors.append('business_validated requires passed business_acceptance')
    if errors:
        print('\n'.join('FAIL: '+e for e in errors),file=sys.stderr)
        print('Result: BLOCKED. Report implemented/tested/released/business-validated states separately.',file=sys.stderr)
        return 1
    print(f'PASS: evidence manifest is structurally valid for claim={claim}. This does not independently verify referenced evidence files.')
    return 0

if __name__=='__main__': raise SystemExit(main())
