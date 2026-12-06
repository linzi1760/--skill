import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'ui_copy_gate.py'


def git(cwd, *args):
    return subprocess.run(['git', *args], cwd=cwd, check=True, text=True, capture_output=True).stdout.strip()


def entry(text, category='field_label', protection='normal', **extra):
    d={"id":"COPY-1","text":text,"surface":"Sample form","paths":["src/**"],"category":category,"purpose":"Identify the input/action/result","evidence":"REQ-1","approved_by":"product-owner","approval_reference":"REQ-1","status":"approved","protection":protection}
    d.update(extra)
    if category in {'help','description','tooltip','onboarding','empty_state','content_guidance'}:
        d.update({"necessity_reason":"User testing found a specific comprehension failure.","display_condition":"Only on first use.","risk_if_removed":"Users cannot discover the next action."})
    if category in {'risk','warning','legal','accessibility','error'}:
        d.setdefault('display_condition','Only when the operation fails.')
    return d


class UICopyGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        git(self.root,'init','-q'); git(self.root,'config','user.email','test@example.com'); git(self.root,'config','user.name','Test')
        (self.root/'src').mkdir()
        (self.root/'src'/'app.tsx').write_text('export const App = () => <button>打开</button>;\n',encoding='utf-8')
        git(self.root,'add','.'); git(self.root,'commit','-qm','baseline')
        self.base=git(self.root,'rev-parse','HEAD')
        self.manifest=self.root/'ui-copy-manifest.json'
        self.write_manifest([])
    def tearDown(self): self.tmp.cleanup()
    def write_manifest(self, entries, removals=None, exemptions=None):
        self.manifest.write_text(json.dumps({"schema_version":"1.0","entries":entries,"approved_removals":removals or [],"exemptions":exemptions or []},ensure_ascii=False,indent=2),encoding='utf-8')
    def run_gate(self):
        return subprocess.run([sys.executable,str(SCRIPT),'check','--base',self.base,'--manifest',str(self.manifest),'--root',str(self.root)],text=True,capture_output=True)
    def test_unregistered_explanatory_copy_is_blocked(self):
        p=self.root/'src'/'app.tsx'; p.write_text(p.read_text(encoding='utf-8').replace('<button>打开</button>','<button>打开</button><p>在这里可以管理所有数据源，帮助你快速完成配置。</p>'),encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('UNREGISTERED UI COPY',r.stderr)
    def test_registered_required_label_passes(self):
        self.write_manifest([entry('新增数据源')])
        p=self.root/'src'/'app.tsx'; p.write_text(p.read_text(encoding='utf-8').replace('<button>打开</button>','<button>新增数据源</button>'),encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr+r.stdout)
    def test_explanatory_copy_requires_necessity_evidence(self):
        e=entry('首次使用时请按此处查看详细说明。','description'); e.pop('necessity_reason')
        self.write_manifest([e])
        p=self.root/'src'/'app.tsx'; p.write_text(p.read_text(encoding='utf-8').replace('<button>打开</button>','<button>打开</button><p>首次使用时请按此处查看详细说明。</p>'),encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('necessity_reason',r.stderr)
    def test_mandatory_copy_deletion_is_blocked(self):
        self.write_manifest([entry('删除后不可恢复',category='warning',protection='mandatory',display_condition='删除前')])
        p=self.root/'src'/'app.tsx'; p.write_text('export const App = () => <div>打开</div>;\n',encoding='utf-8')
        # Put the mandatory copy in baseline first, then reset baseline.
        p.write_text('export const App = () => <div>删除后不可恢复</div>;\n',encoding='utf-8')
        git(self.root,'add','.'); git(self.root,'commit','-qm','add mandatory baseline'); self.base=git(self.root,'rev-parse','HEAD')
        p.write_text('export const App = () => <div>打开</div>;\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('MANDATORY UI COPY REMOVED',r.stderr)
    def test_approved_mandatory_removal_passes(self):
        self.write_manifest([entry('旧提示必须保留',category='warning',protection='mandatory',display_condition='操作前')],removals=[{"text":"旧提示必须保留","paths":["src/**"],"reason":"用户确认该流程已重设计，不再有该风险。","change_id":"CHG-2","approved_by":"user","approval_reference":"对话确认"}])
        p=self.root/'src'/'app.tsx'; p.write_text('export const App = () => <div>旧提示必须保留</div>;\n',encoding='utf-8')
        git(self.root,'add','.'); git(self.root,'commit','-qm','add warning'); self.base=git(self.root,'rev-parse','HEAD')
        p.write_text('export const App = () => <div />;\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr+r.stdout)
    def test_multiline_jsx_copy_is_detected(self):
        p=self.root/'src'/'app.tsx'; p.write_text('export const App = () => (\n  <p>\n    在这里管理所有项目和任务。\n  </p>\n);\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('UNREGISTERED UI COPY',r.stderr)
    def test_scan_recurses_into_directory(self):
        p=self.root/'src'/'app.tsx'; p.write_text('export const App = () => <button>Save</button>;\n',encoding='utf-8')
        out=self.root/'candidates.json'
        r=subprocess.run([sys.executable,str(SCRIPT),'scan','--files','src','--output',str(out),'--root',str(self.root)],text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr); data=json.loads(out.read_text(encoding='utf-8')); self.assertTrue(any(x['text']=='Save' for x in data['candidates']))
    def test_single_word_button_label_is_detected(self):
        p=self.root/'src'/'app.tsx'; p.write_text('export const App = () => <button>Save</button>;\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('UNREGISTERED UI COPY',r.stderr)
    def test_ai_cannot_self_approve_copy(self):
        e=entry('保存更改'); e['approved_by']='assistant'; self.write_manifest([e])
        p=self.root/'src'/'app.tsx'; p.write_text(p.read_text(encoding='utf-8').replace('<button>打开</button>','<button>保存更改</button>'),encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('cannot self-approve',r.stderr)
    def test_source_code_comment_is_not_treated_as_ui_copy(self):
        p=self.root/'src'/'app.tsx'; p.write_text('// 在这里可以管理所有数据源，这只是开发注释。\nexport const App = () => <button>打开</button>;\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr+r.stdout)
    def test_localization_json_single_word_is_detected(self):
        loc=self.root/'src'/'locales'; loc.mkdir(parents=True)
        (loc/'zh-CN.json').write_text('{\"save_button\": \"保存\"}\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('UNREGISTERED UI COPY',r.stderr)
    def test_new_untracked_file_is_scanned(self):
        (self.root/'src'/'new.tsx').write_text('export const Help = () => <p>点击下方按钮开始配置你的账户。</p>;\n',encoding='utf-8')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('UNREGISTERED UI COPY',r.stderr)

if __name__=='__main__': unittest.main()
