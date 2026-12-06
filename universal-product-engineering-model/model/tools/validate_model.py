#!/usr/bin/env python3
from pathlib import Path
import re, json, sys
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'module_manifest.json').read_text(encoding='utf-8'))
source_registry=json.loads((ROOT/'10-公开案例与证据'/'source_registry.json').read_text(encoding='utf-8'))['sources']
if set(source_registry) != {'SRC-08','SRC-09','SRC-10'}: errors=['public source registry must contain only SRC-08, SRC-09, SRC-10']
errors=[]
for m in manifest['modules']:
    p=ROOT/m['path']
    if not p.exists(): errors.append(f"missing module: {m['path']}"); continue
    t=p.read_text(encoding='utf-8')
    required=['模块职责','设计对象与内部结构','设计方法','固定约束与可配置项','设计与实现产物','验收方法','真实历史案例与来源依据','完成判定']
    for s in required:
        if s not in t: errors.append(f"{m['id']} missing section {s}")
    bad=['跨模块关联','参见其他模块','见其他章节','引用其他段落','请阅读其他模块']
    for s in bad:
        if s in t: errors.append(f"{m['id']} contains non-standalone phrase: {s}")
    case=t.split('## 7. 真实历史案例与来源依据',1)[1].split('## 8.',1)[0] if '## 7. 真实历史案例与来源依据' in t else ''
    if '暂无可公开且可追溯' not in case:
        if '来源定位：' not in case or '能够证明：' not in case or '不能证明：' not in case:
            errors.append(f"{m['id']} case lacks traceability or claim boundary")
    if len(t)<1600: errors.append(f"{m['id']} appears too short ({len(t)} chars)")
if errors:
    print('FAIL'); print('\n'.join(errors)); sys.exit(1)
print(f"PASS: {len(manifest['modules'])} standalone modules, {manifest.get('sourceCount', 0)} public source records")
