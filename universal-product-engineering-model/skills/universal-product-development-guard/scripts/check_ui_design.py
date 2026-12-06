#!/usr/bin/env python3
"""Validate the image-first UI design contract before implementation and release."""
from __future__ import annotations
import argparse, fnmatch, hashlib, json, subprocess, sys
from pathlib import Path

AI_NAMES = {"ai", "assistant", "agent", "codex", "claude", "gemini", "chatgpt", "automated"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
REQUIRED_SPEC = ("layout_zones", "components", "interactions", "states", "responsive_rules")


def safe_file(root: Path, rel: str) -> Path:
    p = (root / rel).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError(f"path escapes project root: {rel}")
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def human_approval(by: str) -> bool:
    return bool(by.strip()) and by.strip().lower() not in AI_NAMES


def validate(data: dict, root: Path, phase: str) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != "1.0":
        errors.append('schema_version must be "1.0"')
    for key in ("design_id", "product", "design_mode", "change_scope"):
        if not data.get(key):
            errors.append(f"missing {key}")
    mode = data.get("design_mode")
    if mode not in {"image_first", "existing_reference", "exempt", "non_visual"}:
        errors.append("design_mode must be image_first, existing_reference, exempt, or non_visual")
        return errors

    if mode in {"exempt", "non_visual"}:
        ex = data.get("exemption", {})
        for key in ("reason", "approved_by", "approval_reference"):
            if not str(ex.get(key, "")).strip():
                errors.append(f"{mode} requires exemption.{key}")
        if ex and not human_approval(str(ex.get("approved_by", ""))):
            errors.append("exemption must be approved by a human, not AI")
        if phase == "release" and data.get("acceptance", {}).get("visual_review") not in {"passed", "not_applicable"}:
            errors.append("release requires visual_review passed or not_applicable for an exempt design")
        return errors

    scope = data.get("change_scope", {})
    for key in ("routes", "changed_regions", "preserve_regions"):
        if not isinstance(scope.get(key), list):
            errors.append(f"change_scope.{key} must be an array")

    spec = data.get("implementation_spec", {})
    for key in REQUIRED_SPEC:
        if not isinstance(spec.get(key), list) or not spec.get(key):
            errors.append(f"implementation_spec.{key} must be a non-empty array")
    for key in ("typography", "colors", "spacing"):
        if key not in spec or not isinstance(spec[key], (dict, list)):
            errors.append(f"implementation_spec.{key} must define design tokens or explicit product choices")

    ref = data.get("reference", {})
    rel = str(ref.get("path", "")).strip()
    if not rel:
        errors.append("reference.path is required for image-first or existing-reference UI work")
    else:
        try:
            path = safe_file(root, rel)
            if path.suffix.lower() not in IMAGE_SUFFIXES:
                errors.append("reference.path must point to an image file (.png/.jpg/.webp/.svg)")
            if phase in {"implement", "release"} and not path.is_file():
                errors.append(f"design reference image does not exist: {rel}")
            if path.is_file():
                actual = sha256(path)
                expected = str(ref.get("sha256", "")).lower()
                if not expected:
                    errors.append("reference.sha256 is required when the image exists")
                elif actual != expected:
                    errors.append("reference.sha256 does not match the current design image")
        except ValueError as exc:
            errors.append(str(exc))

    if phase in {"implement", "release"}:
        if ref.get("status") not in {"approved", "preauthorized"}:
            errors.append("implementation requires reference.status approved or preauthorized")
        if not human_approval(str(ref.get("approved_by", ""))):
            errors.append("design image must be approved/preauthorized by the user or a human product owner")
        if not str(ref.get("approval_reference", "")).strip():
            errors.append("reference.approval_reference is required")
        if not scope.get("routes"):
            errors.append("implementation requires at least one affected route or screen")
        if not isinstance(data.get("viewports"), list) or not data.get("viewports"):
            errors.append("implementation requires at least one target viewport")

    if phase == "release":
        acceptance = data.get("acceptance", {})
        for key in ("route_states", "screenshots"):
            if not isinstance(acceptance.get(key), list) or not acceptance.get(key):
                errors.append(f"acceptance.{key} must be a non-empty array")
        if acceptance.get("visual_review") != "passed":
            errors.append("release requires acceptance.visual_review=passed")
        if acceptance.get("interaction_review") != "passed":
            errors.append("release requires acceptance.interaction_review=passed")
        if not human_approval(str(acceptance.get("reviewed_by", ""))):
            errors.append("release review must be attributed to a human reviewer")
        if not str(acceptance.get("review_evidence", "")).strip():
            errors.append("acceptance.review_evidence is required")
        for shot in acceptance.get("screenshots", []):
            shot_path = str(shot.get("path", "")).strip()
            if not shot_path:
                errors.append("each acceptance screenshot requires path")
                continue
            try:
                p = safe_file(root, shot_path)
                if not p.is_file():
                    errors.append(f"acceptance screenshot does not exist: {shot_path}")
            except ValueError as exc:
                errors.append(str(exc))
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--phase", choices=("draft", "implement", "release"), default="implement")
    ap.add_argument("--policy", help="Optional UI path policy; pair with --base to require a design manifest when UI files change")
    ap.add_argument("--base", help="Git base ref used to detect changed UI files")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if args.policy and args.base:
        policy = json.loads(safe_file(root, args.policy).read_text(encoding="utf-8"))
        if policy.get("schema_version") != "1.0":
            print('FAIL: UI design policy schema_version must be "1.0"', file=sys.stderr)
            return 2
        diff = subprocess.run(["git", "diff", "--name-only", "--diff-filter=ACDMRTUXB", args.base, "--"], cwd=root, text=True, capture_output=True)
        if diff.returncode:
            print(f"FAIL: git diff failed: {diff.stderr.strip()}", file=sys.stderr)
            return 2
        changed = {x for x in diff.stdout.splitlines() if x.strip()}
        untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=root, text=True, capture_output=True)
        if untracked.returncode == 0:
            changed.update(x for x in untracked.stdout.splitlines() if x.strip())
        patterns = policy.get("ui_paths", [])
        ui_changed = sorted(path for path in changed if any(fnmatch.fnmatch(path, pat) for pat in patterns))
        manifest_rel = policy.get("design_manifest", args.manifest)
        manifest = safe_file(root, manifest_rel)
        if not ui_changed:
            print("PASS: no changed paths matched the configured UI paths; image-first design gate not required for this change.")
            return 0
        if not manifest.is_file():
            print("FAIL: UI files changed but the configured design manifest is missing: " + str(manifest_rel), file=sys.stderr)
            print("Changed UI paths: " + ", ".join(ui_changed), file=sys.stderr)
            return 1
    else:
        manifest = safe_file(root, args.manifest)
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"FAIL: cannot read design manifest: {exc}", file=sys.stderr)
        return 2
    errors = validate(data, root, args.phase)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        print(f"BLOCKED: UI design {args.phase} gate", file=sys.stderr)
        return 1
    print(f"PASS: UI design {args.phase} contract is structurally valid")
    print("Note: this validates references and declared decisions; it does not judge visual quality or prove usability.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
