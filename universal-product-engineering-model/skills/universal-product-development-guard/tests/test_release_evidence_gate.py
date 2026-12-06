import json, subprocess, sys, tempfile, unittest
from pathlib import Path
SCRIPT=Path(__file__).resolve().parents[1]/'scripts'/'release_evidence_gate.py'
class ReleaseTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.file=Path(self.tmp.name)/'release.json'
  self.data={"schema_version":"1.0","release_id":"REL-1","source_commit":"a"*40,"tested_commit":"a"*40,"artifact_sha256":"b"*64,"checks":{k:{"status":"passed","evidence":f"reports/{k}.txt"} for k in ['unit','integration','browser','device','security','business_acceptance']},"known_limitations":[],"delivery_entrypoint":"https://example.invalid","release_claim":"released"}
 def tearDown(self): self.tmp.cleanup()
 def run_gate(self):
  self.file.write_text(json.dumps(self.data),encoding='utf-8'); return subprocess.run([sys.executable,str(SCRIPT),'--manifest',str(self.file)],text=True,capture_output=True)
 def test_complete_version_bound_evidence_passes_structural_gate(self): self.assertEqual(self.run_gate().returncode,0)
 def test_commit_mismatch_blocks(self): self.data['tested_commit']='c'*40; r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('differs',r.stderr)
 def test_unrun_browser_blocks_release_claim(self): self.data['checks']['browser']={'status':'not_run','reason':'not tested'}; r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('browser status',r.stderr)
 def test_not_applicable_requires_reason(self): self.data['checks']['device']={'status':'not_applicable'}; r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('requires reason',r.stderr)
 def test_business_validated_requires_business_acceptance(self): self.data['checks']['business_acceptance']={'status':'not_run','reason':'no real users'}; self.data['release_claim']='business_validated'; r=self.run_gate(); self.assertEqual(r.returncode,1)
if __name__=='__main__': unittest.main()
