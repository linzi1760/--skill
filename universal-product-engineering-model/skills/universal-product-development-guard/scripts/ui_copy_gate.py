#!/usr/bin/env python3
"""Heuristic UI-copy change gate. Stdlib only; human review remains mandatory."""
from __future__ import annotations
import argparse
import fnmatch
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

SUPPORTED = {'.js', '.jsx', '.ts', '.tsx', '.vue', '.svelte', '.html', '.htm', '.mjs', '.cjs', '.json', '.yaml', '.yml', '.arb', '.po'}
EXPLANATORY = {'help', 'description', 'tooltip', 'onboarding', 'empty_state', 'content_guidance'}
MANDATORY_CATEGORIES = {'risk', 'warning', 'legal', 'accessibility', 'error'}
UI_ATTRS = (
    'label', 'title', 'placeholder', 'aria-label', 'ariaLabel', 'alt',
    'helperText', 'description', 'tooltip', 'hint', 'emptyText', 'emptyState',
    'confirmText', 'errorText', 'successText', 'message', 'caption', 'subtitle',
    'buttonText', 'accessibilityLabel', 'accessibleName', 'contentDescription',
    'helpText', 'warningText', 'riskText', 'aria-description', 'ariaDescription'
)
ATTR_RE = re.compile(r"(?:\b(?:" + '|'.join(re.escape(x) for x in UI_ATTRS) + r")\s*[:=]\s*)(['\"`])((?:\\.|(?!\1).)*?)\1")
CALL_RE = re.compile(r"\b(?:toast|alert|confirm|notify|showToast|setError|setMessage|showMessage|announce)\s*\(\s*(['\"`])((?:\\.|(?!\1).)*?)\1")
JSX_TEXT_RE = re.compile(r">\s*([^<>{}\n][^<>{}]*?)\s*<")
HTML_TEXT_RE = re.compile(r">\s*([^<>{}\n][^<>{}]*?)\s*<")
MULTILINE_JSX_TEXT_RE = re.compile(r">\s*([^<>{}]+?)\s*<", re.S)
JSON_KV_RE = re.compile(r'''["']([^"']+)["']\s*:\s*["']((?:\\.|[^"'])*)["']''')
YAML_KV_RE = re.compile(r'''^\s*([A-Za-z0-9_.-]+)\s*:\s*["']?(.+?)["']?\s*$''')
PO_MSG_RE = re.compile(r'''^\s*msg(?:id|str)\s+["'](.+)["']\s*$''')

@dataclass(frozen=True)
class Candidate:
    path: str
    line: int
    text: str
    source: str


def norm(text: str) -> str:
    text = text.replace('\\n', ' ').replace('\\t', ' ')
    return re.sub(r'\s+', ' ', text).strip()


def looks_like_copy(text: str) -> bool:
    t = norm(text)
    if not t or len(t) > 500:
        return False
    # UI-context patterns are already strong signals; retain short labels such as
    # Save / OK / Go rather than silently missing them. Filter only obvious
    # non-copy payloads (paths, URLs, numeric literals, hashes).
    if re.fullmatch(r'[0-9\s.,:;+-]+', t):
        return False
    if re.search(r'https?://|^[/#.]|\.(?:png|jpe?g|svg|css|js|ts)$', t, re.I):
        return False
    if re.fullmatch(r'#[0-9a-fA-F]{3,8}', t):
        return False
    if t.startswith(('var(', 'calc(', 'url(')):
        return False
    return bool(re.search(r'[\u3400-\u9fffA-Za-z]', t))


def is_comment_line(line: str) -> bool:
    s = line.strip()
    return (not s or s.startswith(('//', '/*', '*', '*/', '<!--', '-->', '#')))


def extract_candidates(path: str, line_no: int, line: str) -> list[Candidate]:
    normalized_path = path.replace('\\', '/').lower()
    if normalized_path.endswith(('/ui-copy-manifest.json', '/change-scope.json', '/release-evidence.json')):
        return []  # Governance metadata is not application UI copy.
    if is_comment_line(line):
        return []
    # Exclude obvious developer-only diagnostics and test descriptions.
    if re.search(r'\b(console\.(?:log|debug|info)|logger\.|describe\s*\(|it\s*\(|test\s*\(|expect\s*\()', line):
        return []
    found: list[Candidate] = []
    for m in ATTR_RE.finditer(line):
        value = norm(m.group(2))
        if looks_like_copy(value):
            found.append(Candidate(path, line_no, value, 'ui-attribute'))
    for m in CALL_RE.finditer(line):
        value = norm(m.group(2))
        if looks_like_copy(value):
            found.append(Candidate(path, line_no, value, 'ui-feedback-call'))
    # JSX/HTML child text. This is intentionally heuristic and must be followed by review.
    for m in JSX_TEXT_RE.finditer(line):
        value = norm(m.group(1))
        if looks_like_copy(value):
            found.append(Candidate(path, line_no, value, 'jsx-html-text'))
    # Some template literals are plain text between tags without a closing tag on same line.
    if '>' in line and '<' not in line.split('>', 1)[1]:
        tail = norm(line.split('>', 1)[1])
        if looks_like_copy(tail) and not tail.startswith(('{', '//', '/*')):
            found.append(Candidate(path, line_no, tail, 'template-tail'))
    # Localization/catalog files: scan values in known catalog paths or UI-key properties.
    suffix = Path(path).suffix.lower()
    lower_path = path.lower()
    catalog_path = any(token in lower_path for token in ('locale', 'i18n', 'translation', 'messages', 'strings'))
    if suffix in {'.json', '.arb'}:
        for m in JSON_KV_RE.finditer(line):
            key, value = m.group(1), norm(m.group(2))
            key_hint = any(token in key.lower() for token in ('label','title','placeholder','description','tooltip','message','error','warning','empty','help','button','aria','caption','hint','save','cancel','delete','confirm'))
            if (catalog_path or key_hint) and looks_like_copy(value):
                found.append(Candidate(path, line_no, value, 'localization-json'))
    elif suffix in {'.yaml', '.yml'} and catalog_path:
        m = YAML_KV_RE.match(line)
        if m and looks_like_copy(m.group(2)):
            found.append(Candidate(path, line_no, norm(m.group(2)), 'localization-yaml'))
    elif suffix == '.po':
        m = PO_MSG_RE.match(line)
        if m and looks_like_copy(m.group(1)):
            found.append(Candidate(path, line_no, norm(m.group(1)), 'gettext-catalog'))
    # De-duplicate same text/source hit on a line.
    seen = set(); result = []
    for c in found:
        key = (c.text, c.source)
        if key not in seen:
            seen.add(key); result.append(c)
    return result



def extract_candidates_from_text(path: str, content: str) -> list[Candidate]:
    """Extract candidate UI strings from a full source file, including multiline JSX text."""
    found: list[Candidate] = []
    lines = content.splitlines()
    for i, line in enumerate(lines, 1):
        found.extend(c for c in extract_candidates(path, i, line) if c.source not in {'jsx-html-text', 'template-tail'})
    # Capture text nodes split across lines, e.g. <p>\n  Save changes\n</p>.
    cleaned = re.sub(r'<!--.*?-->', '', content, flags=re.S)
    cleaned = re.sub(r'\{\/\*.*?\*\/\}', '', cleaned, flags=re.S)
    for m in MULTILINE_JSX_TEXT_RE.finditer(cleaned):
        value = norm(m.group(1))
        if not looks_like_copy(value):
            continue
        line_no = cleaned.count('\n', 0, m.start(1)) + 1
        found.append(Candidate(path, line_no, value, 'jsx-multiline-text'))
    seen=set(); result=[]
    for c in found:
        key=(c.path,c.line,c.text,c.source)
        if key not in seen:
            seen.add(key); result.append(c)
    return result

def load_manifest(path: Path) -> dict:
    if not path.exists():
        raise ValueError(f'UI copy manifest not found: {path}')
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema_version') != '1.0':
        raise ValueError('Unsupported or missing schema_version; expected "1.0".')
    for key in ('entries', 'approved_removals', 'exemptions'):
        if key not in data or not isinstance(data[key], list):
            raise ValueError(f'Manifest field "{key}" must be an array.')
    return data


def entry_errors(entry: dict) -> list[str]:
    errors = []
    for key in ('id', 'text', 'surface', 'category', 'purpose', 'evidence', 'approved_by', 'approval_reference', 'status', 'protection'):
        if not str(entry.get(key, '')).strip():
            errors.append(f'missing {key}')
    if entry.get('status') != 'approved':
        errors.append('status must be approved')
    approver = str(entry.get('approved_by', '')).strip().lower()
    if approver in {'assistant', 'ai', 'agent', 'chatgpt', 'codex', 'claude', 'gemini', 'automated'}:
        errors.append('AI/agent cannot self-approve UI copy; record a human product owner/reviewer')
    if entry.get('protection') not in {'mandatory', 'normal', 'optional'}:
        errors.append('protection must be mandatory, normal, or optional')
    if not isinstance(entry.get('paths'), list) or not entry.get('paths'):
        errors.append('paths must list the source file/glob where this copy is allowed')
    category = entry.get('category')
    if category in EXPLANATORY:
        for key in ('necessity_reason', 'display_condition', 'risk_if_removed'):
            if not str(entry.get(key, '')).strip():
                errors.append(f'explanatory copy missing {key}')
    if category in MANDATORY_CATEGORIES and not str(entry.get('display_condition', '')).strip():
        errors.append('risk/error/legal/accessibility copy requires display_condition')
    return errors


def find_entry(text: str, path: str, entries: list[dict]) -> dict | None:
    for e in entries:
        if norm(str(e.get('text', ''))) != norm(text):
            continue
        paths = e.get('paths', [])
        if any(fnmatch.fnmatch(path, pat) or fnmatch.fnmatch('/' + path, pat) for pat in paths):
            return e
    return None


def is_exempt(c: Candidate, exemptions: list[dict]) -> bool:
    for e in exemptions:
        if norm(str(e.get('text', ''))) != c.text:
            continue
        if not str(e.get('reason', '')).strip() or not str(e.get('approved_by', '')).strip():
            continue
        pattern = e.get('path', '**')
        if fnmatch.fnmatch(c.path, pattern) or fnmatch.fnmatch('/' + c.path, pattern):
            return True
    return False


def approved_removal(text: str, path: str, removals: list[dict]) -> bool:
    for r in removals:
        if norm(str(r.get('text', ''))) == norm(text) and str(r.get('reason', '')).strip() and str(r.get('approved_by', '')).strip() and str(r.get('change_id', '')).strip():
            paths = r.get('paths', [])
            if any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch('/' + path, p) for p in paths):
                return True
    return False


def git_diff(root: Path, base: str) -> tuple[list[Candidate], list[Candidate], list[str]]:
    p = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=ACDMRTUXB', base, '--'], cwd=root, text=True, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or 'git diff failed')
    changed = set(x for x in p.stdout.splitlines() if x.strip())
    p2 = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'], cwd=root, text=True, capture_output=True)
    if p2.returncode == 0:
        changed.update(x for x in p2.stdout.splitlines() if x.strip())
    added: list[Candidate] = []; removed: list[Candidate] = []
    for rel in sorted(changed):
        if Path(rel).suffix.lower() not in SUPPORTED:
            continue
        new_path = root / rel
        new_content = ''
        if new_path.is_file():
            try: new_content = new_path.read_text(encoding='utf-8')
            except UnicodeDecodeError: continue
        old_proc = subprocess.run(['git', 'show', f'{base}:{rel}'], cwd=root, text=True, capture_output=True)
        old_content = old_proc.stdout if old_proc.returncode == 0 else ''
        old_candidates = extract_candidates_from_text(rel, old_content)
        new_candidates = extract_candidates_from_text(rel, new_content)
        old_counts = {}
        for c in old_candidates: old_counts[(c.text,c.source)] = old_counts.get((c.text,c.source),0)+1
        new_counts = {}
        for c in new_candidates: new_counts[(c.text,c.source)] = new_counts.get((c.text,c.source),0)+1
        seen_new={}; seen_old={}
        for c in new_candidates:
            key=(c.text,c.source); seen_new[key]=seen_new.get(key,0)+1
            if seen_new[key] > old_counts.get(key,0): added.append(c)
        for c in old_candidates:
            key=(c.text,c.source); seen_old[key]=seen_old.get(key,0)+1
            if seen_old[key] > new_counts.get(key,0): removed.append(c)
    return added, removed, sorted(changed)


def scan_files(root: Path, files: Iterable[str]) -> list[Candidate]:
    found = []
    candidates: list[Path] = []
    for rel in files:
        fp = root / rel
        if fp.is_dir():
            candidates.extend(x for x in fp.rglob('*') if x.is_file() and x.suffix.lower() in SUPPORTED)
        elif fp.is_file() and fp.suffix.lower() in SUPPORTED:
            candidates.append(fp)
    for fp in sorted(set(candidates)):
        rel = fp.relative_to(root).as_posix()
        try:
            found.extend(extract_candidates_from_text(rel, fp.read_text(encoding='utf-8')))
        except UnicodeDecodeError:
            continue
    return found


def report_candidates(candidates: list[Candidate]) -> list[dict]:
    return [asdict(c) for c in candidates]


def do_check(args) -> int:
    root = Path(args.root).resolve(); manifest = load_manifest(Path(args.manifest))
    added, removed, files = git_diff(root, args.base)
    failures = []; warnings = []
    for c in added:
        if is_exempt(c, manifest['exemptions']):
            continue
        entry = find_entry(c.text, c.path, manifest['entries'])
        if not entry:
            failures.append(f'UNREGISTERED UI COPY: {c.path}:{c.line}: {c.text!r} ({c.source})')
            continue
        errors = entry_errors(entry)
        if errors:
            failures.append(f'INVALID COPY ENTRY {entry.get("id")}: {c.path}:{c.line}: ' + '; '.join(errors))
    for c in removed:
        entry = find_entry(c.text, c.path, manifest['entries'])
        if entry and entry.get('protection') == 'mandatory' and not approved_removal(c.text, c.path, manifest['approved_removals']):
            failures.append(f'MANDATORY UI COPY REMOVED WITHOUT APPROVAL: {c.path}: {c.text!r} ({entry.get("id")})')
    # Validate the entire catalog, not only entries touched by the diff.
    ids = set()
    for e in manifest['entries']:
        eid = e.get('id')
        if eid in ids: failures.append(f'DUPLICATE UI COPY ID: {eid}')
        ids.add(eid)
        errs = entry_errors(e)
        if errs: failures.append(f'INVALID MANIFEST ENTRY {eid}: ' + '; '.join(errs))
    print(f'UI copy gate: base={args.base}; changed_source_files={len(set(files))}; added_candidates={len(added)}; removed_candidates={len(removed)}')
    if warnings: print('\n'.join('WARNING: '+x for x in warnings))
    if failures:
        print('\n'.join('FAIL: '+x for x in failures), file=sys.stderr)
        print('Result: BLOCKED. Review the candidate, register approved copy with evidence, or add a narrow documented exemption.', file=sys.stderr)
        return 1
    print('Result: PASS for detected candidates. Manual source/DOM/screenshot review is still required because detection is heuristic.')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='command', required=True)
    check = sub.add_parser('check', help='Check added/removed UI-copy candidates against a manifest')
    check.add_argument('--base', required=True, help='Git ref used as the change baseline')
    check.add_argument('--manifest', required=True)
    check.add_argument('--root', default='.')
    check.set_defaults(func=do_check)
    scan = sub.add_parser('scan', help='Inventory likely UI-copy candidates for baseline review')
    scan.add_argument('--files', nargs='+', required=True)
    scan.add_argument('--output')
    scan.add_argument('--root', default='.')
    def do_scan(args):
        root=Path(args.root).resolve(); candidates=scan_files(root,args.files)
        payload={'scanner':'heuristic','manual_review_required':True,'count':len(candidates),'candidates':report_candidates(candidates)}
        out=json.dumps(payload,ensure_ascii=False,indent=2)
        if args.output: Path(args.output).write_text(out+'\n',encoding='utf-8')
        print(out)
        return 0
    scan.set_defaults(func=do_scan)
    validate = sub.add_parser('validate-manifest', help='Validate the UI copy manifest schema and entries')
    validate.add_argument('--manifest', required=True)
    def do_validate(args):
        data=load_manifest(Path(args.manifest)); errs=[]; ids=set()
        for e in data['entries']:
            if e.get('id') in ids: errs.append(f'duplicate id {e.get("id")}')
            ids.add(e.get('id'))
            errs += [f'{e.get("id")}: {x}' for x in entry_errors(e)]
        if errs:
            print('\n'.join(errs),file=sys.stderr); return 1
        print(f'PASS: {len(data["entries"])} UI copy entries validated.')
        return 0
    validate.set_defaults(func=do_validate)
    args=ap.parse_args(); return args.func(args)

if __name__ == '__main__':
    raise SystemExit(main())
