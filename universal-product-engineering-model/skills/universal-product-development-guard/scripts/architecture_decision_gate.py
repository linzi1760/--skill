#!/usr/bin/env python3
"""Validate an architecture decision record before it is accepted."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

AI_NAMES = {"ai", "assistant", "agent", "codex", "claude", "gemini", "chatgpt", "automated"}
REQUIRED = ("adr_id", "title", "scope", "context", "constraints", "quality_attributes", "options", "selected_option_id", "rationale", "tradeoffs", "security", "operations", "data", "migration", "evidence")


def validate(d: dict, phase: str) -> list[str]:
    errors = []
    required = ("adr_id", "title", "scope", "context") if phase == "draft" else REQUIRED
    for key in required:
        if key not in d or d[key] in (None, "", [], {}): errors.append(f"missing or empty {key}")
    options = d.get("options", [])
    if not isinstance(options, list): options = []
    ids = {x.get("id") for x in options}
    if phase == "accepted" and len(options) < 2: errors.append("accepted ADR requires at least two considered options")
    if d.get("selected_option_id") and d.get("selected_option_id") not in ids: errors.append("selected_option_id must reference an option")
    if phase == "accepted":
        if d.get("status") != "accepted": errors.append('status must be "accepted"')
        evidence = d.get("evidence", [])
        if not isinstance(evidence, list) or not evidence:
            errors.append("accepted ADR requires traceable evidence entries")
        else:
            for i, item in enumerate(evidence):
                if not str(item.get("source_ref", "")).strip() or not str(item.get("finding", "")).strip():
                    errors.append(f"evidence[{i}] requires source_ref and finding")
        approver = str(d.get("accepted_by", "")).strip()
        if not approver or approver.lower() in AI_NAMES: errors.append("accepted ADR requires a human decision owner")
        if not str(d.get("approval_reference", "")).strip(): errors.append("approval_reference is required")
        for key in ("security", "operations", "data", "migration"):
            if not isinstance(d.get(key), dict) or not d[key]: errors.append(f"{key} must be a populated decision object")
    auth = d.get("security", {}).get("identity_strategy") if isinstance(d.get("security"), dict) else None
    if auth == "oidc_sso" and not d.get("security", {}).get("identity_provider"):
        errors.append("OIDC SSO decision requires identity_provider or an explicit provider-selection plan")
    return errors


def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--adr",required=True); ap.add_argument("--phase",choices=("draft","accepted"),default="draft")
    args=ap.parse_args()
    try:
        d=json.loads(Path(args.adr).read_text(encoding="utf-8"))
        if d.get("schema_version")!="1.0": raise ValueError('schema_version must be "1.0"')
        errors=validate(d,args.phase)
    except Exception as exc:
        print(f"FAIL: {exc}",file=sys.stderr); return 2
    if errors:
        for e in errors: print(f"FAIL: {e}",file=sys.stderr)
        return 1
    print(f"PASS: architecture decision record is structurally valid for phase={args.phase}; this does not prove the chosen architecture is optimal.")
    return 0

if __name__=="__main__": raise SystemExit(main())
