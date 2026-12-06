#!/usr/bin/env python3
"""Verify local evidence files and artifact hashes referenced by a release manifest."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
from urllib.parse import urlparse


def inside(root: Path, rel: str) -> Path:
    p=(root/rel).resolve()
    if not p.is_relative_to(root.resolve()): raise ValueError(f"evidence path escapes root: {rel}")
    return p


def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()


def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--manifest",required=True); ap.add_argument("--root",default=".")
    args=ap.parse_args(); root=Path(args.root).resolve()
    try: d=json.loads(inside(root,args.manifest).read_text(encoding="utf-8"))
    except Exception as exc: print(f"FAIL: {exc}",file=sys.stderr); return 2
    errors=[]; verified=[]; external=[]
    for name,item in d.get("checks",{}).items():
        if item.get("status")!="passed": continue
        ref=str(item.get("evidence","")).strip()
        if not ref: errors.append(f"{name}: missing evidence"); continue
        if urlparse(ref).scheme in {"http","https"}:
            external.append(ref); continue
        try:
            p=inside(root,ref)
            if not p.is_file(): errors.append(f"{name}: evidence file not found: {ref}")
            else: verified.append({"check":name,"path":ref,"sha256":digest(p)})
        except ValueError as exc: errors.append(str(exc))
    artifact_path=str(d.get("artifact_path","")).strip()
    if d.get("release_claim") in {"release_ready","released","business_validated"}:
        if not artifact_path: errors.append("release claim requires artifact_path for local hash verification")
        else:
            try:
                p=inside(root,artifact_path)
                if not p.is_file(): errors.append(f"artifact not found: {artifact_path}")
                else:
                    actual=digest(p); expected=str(d.get("artifact_sha256","")).lower()
                    if actual!=expected: errors.append("artifact_sha256 does not match the actual artifact")
                    else: verified.append({"artifact":artifact_path,"sha256":actual})
            except ValueError as exc: errors.append(str(exc))
    if errors:
        for e in errors: print(f"FAIL: {e}",file=sys.stderr)
        return 1
    print(json.dumps({"verified_local_files":verified,"external_references_not_fetched":external},ensure_ascii=False,indent=2))
    print("PASS: local evidence files and declared artifact hash verified. External URLs and the semantic truth of evidence require separate review.")
    return 0

if __name__=="__main__": raise SystemExit(main())
