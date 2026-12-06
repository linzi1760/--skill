import json, subprocess, sys, tempfile, unittest
from pathlib import Path
SCRIPT=Path(__file__).resolve().parents[1]/'scripts'/'change_scope_gate.py'
def git(cwd,*args): return subprocess.run(['git',*args],cwd=cwd,check=True,text=True,capture_output=True).stdout.strip()
class ScopeTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); (self.root/'src'/'feature').mkdir(parents=True); (self.root/'src'/'auth').mkdir(parents=True)
  git(self.root,'init','-q'); git(self.root,'config','user.email','test@example.com'); git(self.root,'config','user.name','Test')
  (self.root/'src'/'feature'/'a.ts').write_text('export const a=1;'); (self.root/'src'/'auth'/'auth.ts').write_text('export const auth=1;')
  git(self.root,'add','.'); git(self.root,'commit','-qm','base'); self.base=git(self.root,'rev-parse','HEAD')
  self.scope=self.root/'scope.json'
 def tearDown(self): self.tmp.cleanup()
 def run_gate(self): return subprocess.run([sys.executable,str(SCRIPT),'--base',self.base,'--scope',str(self.scope),'--root',str(self.root)],text=True,capture_output=True)
 def write(self,**kw):
  d={"schema_version":"1.0","allowed_paths":["src/feature/**"],"forbidden_paths":["src/auth/**"],"approved_dependencies":[],"must_preserve":[]}; d.update(kw); self.scope.write_text(json.dumps(d),encoding='utf-8')
 def test_allowed_path_passes(self):
  self.write(); (self.root/'src'/'feature'/'a.ts').write_text('export const a=2;'); r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr)
 def test_out_of_scope_path_blocks(self):
  self.write(); (self.root/'src'/'auth'/'auth.ts').write_text('export const auth=2;'); r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('FORBIDDEN PATH',r.stderr)
 def test_tracked_scope_manifest_change_is_not_automatically_allowed(self):
  self.write(); git(self.root,'add','scope.json'); git(self.root,'commit','-qm','add scope baseline'); self.base=git(self.root,'rev-parse','HEAD')
  self.write(allowed_paths=['src/feature/**','src/auth/**']); r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('OUT-OF-SCOPE',r.stderr)
 def test_approved_dependency_requires_reason_and_reference(self):
  self.write(approved_dependencies=[{"path":"src/shared/auth-contract.ts","reason":"The feature requires the existing auth contract to expose one scope claim.","approved_by":"user","approval_reference":"REQ-2"}]); (self.root/'src'/'shared').mkdir(parents=True); (self.root/'src'/'shared'/'auth-contract.ts').write_text('export const scope=2;'); r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr)
if __name__=='__main__': unittest.main()
