#!/usr/bin/env python3
"""Map changed files to affected modules and require their regression tests."""
from __future__ import annotations
import argparse, fnmatch, json, subprocess, sys
from pathlib import Path


def git_names(root: Path, base: str) -> set[str]:
    p = subprocess.run(["git", "diff", "--name-only", "--diff-filter=ACDMRTUXB", base, "--"], cwd=root, text=True, capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or "git diff failed")
    changed = {x for x in p.stdout.splitlines() if x.strip()}
    u = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=root, text=True, capture_output=True)
    if u.returncode == 0:
        changed.update(x for x in u.stdout.splitlines() if x.strip())
    return changed


def match(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def analyze(changed: set[str], data: dict, strict_unmapped: bool) -> tuple[dict, list[str]]:
    nodes = data.get("nodes", [])
    errors: list[str] = []
    by_id = {n.get("id"): n for n in nodes if n.get("id")}
    if len(by_id) != len(nodes):
        errors.append("node ids must be present and unique")
    direct = set()
    mapped_paths = set()
    ignored = data.get("ignored_paths", [])
    for path in sorted(changed):
        if match(path, ignored):
            continue
        hits = [n["id"] for n in nodes if match(path, n.get("paths", []))]
        if hits:
            direct.update(hits)
            mapped_paths.add(path)
        elif strict_unmapped:
            errors.append(f"changed path is not mapped to an impact node: {path}")
    reverse: dict[str, set[str]] = {k: set() for k in by_id}
    for node_id, node in by_id.items():
        for dep in node.get("depends_on", []):
            if dep not in by_id:
                errors.append(f"{node_id} depends on unknown node {dep}")
            else:
                reverse[dep].add(node_id)
    impacted = set(direct)
    frontier = list(direct)
    while frontier:
        current = frontier.pop()
        for child in reverse.get(current, set()):
            if child not in impacted:
                impacted.add(child)
                frontier.append(child)
    tests = sorted({test for node_id in impacted for test in by_id[node_id].get("regression_tests", [])})
    report = {
        "changed_paths": sorted(changed),
        "mapped_paths": sorted(mapped_paths),
        "direct_nodes": sorted(direct),
        "impacted_nodes": sorted(impacted),
        "required_regression_tests": tests,
    }
    return report, errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True)
    ap.add_argument("--map", dest="map_file", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--results", help="Optional JSON test-results file; required tests must be passed")
    ap.add_argument("--report", help="Write the impact report as JSON")
    ap.add_argument("--strict-unmapped", action="store_true")
    ap.add_argument("--require-results", action="store_true", help="Fail when impacted nodes require regression tests but no results file is supplied")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    try:
        data = json.loads((root / args.map_file).read_text(encoding="utf-8"))
        if data.get("schema_version") != "1.0":
            raise ValueError('impact map schema_version must be "1.0"')
        changed = git_names(root, args.base)
        changed.discard(args.map_file)
        if args.results: changed.discard(args.results)
        if args.report: changed.discard(args.report)
        report, errors = analyze(changed, data, args.strict_unmapped)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    if args.require_results and report["required_regression_tests"] and not args.results:
        errors.append("--require-results needs --results with outcomes for every impacted regression test")
    if args.results:
        results = json.loads((root / args.results).read_text(encoding="utf-8"))
        by_test = {x.get("id"): x for x in results.get("results", [])}
        for test_id in report["required_regression_tests"]:
            item = by_test.get(test_id)
            if not item or item.get("status") != "passed":
                errors.append(f"required regression test not passed: {test_id}")
            elif not str(item.get("evidence", "")).strip():
                errors.append(f"passed regression test has no evidence: {test_id}")
    if args.report:
        out = root / args.report
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: impact analysis completed. This is only as complete as the maintained dependency map.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
