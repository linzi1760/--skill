import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'scripts'

def run(script,*args,cwd=None):
    return subprocess.run([sys.executable,str(SCRIPTS/script),*map(str,args)],cwd=cwd,text=True,capture_output=True)

def git(cwd,*args):
    return subprocess.run(['git',*args],cwd=cwd,check=True,text=True,capture_output=True).stdout.strip()

class DesignGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/'design').mkdir(); (self.root/'shots').mkdir()
        self.image=self.root/'design'/'screen.png'; self.image.write_bytes(b'approved-mockup')
        self.shot=self.root/'shots'/'actual.png'; self.shot.write_bytes(b'actual-screen')
        self.data={"schema_version":"1.0","design_id":"DS-1","product":"Sample","design_mode":"image_first",
          "change_scope":{"routes":["/home"],"changed_regions":["main"],"preserve_regions":["header"]},
          "reference":{"path":"design/screen.png","sha256":hashlib.sha256(self.image.read_bytes()).hexdigest(),"status":"approved","approved_by":"user","approval_reference":"conversation-confirmation"},
          "implementation_spec":{"layout_zones":["header","main"],"components":["sidebar","table"],"interactions":["collapse"],"states":["default","empty"],"responsive_rules":["sidebar collapses"],"typography":{},"colors":{},"spacing":{}},
          "viewports":[{"name":"desktop","width":1440,"height":900}],
          "acceptance":{"route_states":[{"route":"/home","state":"default"}],"screenshots":[{"path":"shots/actual.png"}],"visual_review":"passed","interaction_review":"passed","reviewed_by":"product-owner","review_evidence":"review-1"}}
        self.file=self.root/'design-manifest.json'; self.write()
    def tearDown(self): self.tmp.cleanup()
    def write(self): self.file.write_text(json.dumps(self.data),encoding='utf-8')
    def gate(self,phase): return run('check_ui_design.py','--manifest','design-manifest.json','--root',self.root,'--phase',phase)
    def test_approved_image_allows_implementation(self):
        r=self.gate('implement'); self.assertEqual(r.returncode,0,r.stderr)
    def test_missing_image_blocks_implementation(self):
        self.image.unlink(); r=self.gate('implement'); self.assertEqual(r.returncode,1); self.assertIn('does not exist',r.stderr)
    def test_changed_image_hash_blocks_implementation(self):
        self.image.write_bytes(b'changed'); r=self.gate('implement'); self.assertEqual(r.returncode,1); self.assertIn('sha256',r.stderr)
    def test_ai_cannot_approve_design(self):
        self.data['reference']['approved_by']='assistant'; self.write(); r=self.gate('implement'); self.assertEqual(r.returncode,1); self.assertIn('human',r.stderr)
    def test_missing_interaction_spec_blocks(self):
        self.data['implementation_spec']['interactions']=[]; self.write(); r=self.gate('implement'); self.assertEqual(r.returncode,1)
    def test_release_requires_visual_and_interaction_review(self):
        self.data['acceptance']['visual_review']='pending'; self.write(); r=self.gate('release'); self.assertEqual(r.returncode,1)
    def test_release_passes_with_image_and_screenshot_evidence(self):
        r=self.gate('release'); self.assertEqual(r.returncode,0,r.stderr)
    def test_small_fix_exemption_requires_human_reason(self):
        self.data['design_mode']='exempt'; self.data['exemption']={"reason":"one-pixel border bug only; no layout change","approved_by":"user","approval_reference":"request-1"}; self.write(); r=self.gate('implement'); self.assertEqual(r.returncode,0,r.stderr)

class ChangeImpactTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        for p in ['src/shared','src/pages','src/reports']:
            (self.root/p).mkdir(parents=True)
        git(self.root,'init','-q'); git(self.root,'config','user.email','test@example.com'); git(self.root,'config','user.name','Test')
        (self.root/'src/shared/button.ts').write_text('v1'); (self.root/'src/pages/home.ts').write_text('v1'); (self.root/'src/reports/report.ts').write_text('v1')
        git(self.root,'add','.'); git(self.root,'commit','-qm','base'); self.base=git(self.root,'rev-parse','HEAD')
        self.map={"schema_version":"1.0","nodes":[
          {"id":"button","paths":["src/shared/button.ts"],"depends_on":[],"regression_tests":["ui:button"]},
          {"id":"home","paths":["src/pages/**"],"depends_on":["button"],"regression_tests":["e2e:home"]},
          {"id":"report","paths":["src/reports/**"],"depends_on":["home"],"regression_tests":["e2e:report"]}]}
        (self.root/'impact-map.json').write_text(json.dumps(self.map),encoding='utf-8')
    def tearDown(self): self.tmp.cleanup()
    def run_gate(self,*extra): return run('change_impact_gate.py','--base',self.base,'--map','impact-map.json','--root',self.root,*extra,cwd=self.root)
    def test_transitive_dependents_are_included(self):
        (self.root/'src/shared/button.ts').write_text('v2')
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr); self.assertIn('report',r.stdout); self.assertIn('e2e:report',r.stdout)
    def test_required_regression_tests_must_pass(self):
        (self.root/'src/shared/button.ts').write_text('v2')
        results={"results":[{"id":x,"status":"passed","evidence":"CI run 123"} for x in ['ui:button','e2e:home','e2e:report']]}
        (self.root/'results.json').write_text(json.dumps(results),encoding='utf-8')
        r=self.run_gate('--results','results.json'); self.assertEqual(r.returncode,0,r.stderr)
    def test_missing_regression_result_blocks(self):
        (self.root/'src/shared/button.ts').write_text('v2')
        (self.root/'results.json').write_text(json.dumps({"results":[]}),encoding='utf-8')
        r=self.run_gate('--results','results.json'); self.assertEqual(r.returncode,1); self.assertIn('not passed',r.stderr)
    def test_unmapped_path_blocks_in_strict_mode(self):
        (self.root/'src/unknown.ts').write_text('x')
        r=self.run_gate('--strict-unmapped'); self.assertEqual(r.returncode,1); self.assertIn('not mapped',r.stderr)
    def test_require_results_blocks_when_results_file_missing(self):
        (self.root/'src/shared/button.ts').write_text('v2')
        r=self.run_gate('--strict-unmapped','--require-results'); self.assertEqual(r.returncode,1); self.assertIn('needs --results',r.stderr)
    def test_ignored_documentation_path_does_not_block_strict_mode(self):
        (self.root/'docs').mkdir(); (self.root/'docs'/'notes.md').write_text('doc')
        self.map['ignored_paths']=['docs/**']; (self.root/'impact-map.json').write_text(json.dumps(self.map),encoding='utf-8')
        r=self.run_gate('--strict-unmapped'); self.assertEqual(r.returncode,0,r.stderr)
    def test_unknown_dependency_blocks(self):
        self.map['nodes'][1]['depends_on']=['missing']; (self.root/'impact-map.json').write_text(json.dumps(self.map),encoding='utf-8')
        (self.root/'src/shared/button.ts').write_text('v2')
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('unknown node',r.stderr)

class BusinessGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.file=Path(self.tmp.name)/'business.json'
        self.data={"schema_version":"1.0","case_id":"BC-1","product_name":"Tool","customer_segment":"small teams","problem_statement":"manual reconciliation is slow",
          "evidence":[{"source_ref":"interview-01","observation":"3 teams report weekly manual reconciliation"}],"alternatives":["spreadsheets","existing SaaS"],
          "value_hypotheses":[{"metric":"hours_saved","baseline":10,"target":3,"validation_method":"pilot timing"}],
          "business_model":{"type":"subscription","revenue_per_unit":100,"variable_cost_per_unit":20,"fixed_cost_per_period":800},
          "pilot":{"success_metrics":["time saved >= 50%"],"stop_conditions":["no team completes core task"]},"decision":{"status":"pilot","rationale":"run a limited pilot"}}
    def tearDown(self): self.tmp.cleanup()
    def run_gate(self,phase='decision'):
        self.file.write_text(json.dumps(self.data),encoding='utf-8'); return run('business_validation_gate.py','--manifest',self.file,'--phase',phase)
    def test_business_case_calculates_break_even(self):
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr); self.assertIn('10',r.stdout)
    def test_decision_without_traceable_evidence_blocks(self):
        self.data['evidence'][0].pop('source_ref'); r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('source_ref',r.stderr)
    def test_negative_unit_contribution_blocks_decision(self):
        self.data['business_model']['revenue_per_unit']=10; self.data['business_model']['variable_cost_per_unit']=20
        r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('not positive',r.stderr)
    def test_internal_efficiency_model_is_supported(self):
        self.data['business_model']={"type":"internal_efficiency","benefit_per_period":1000,"cost_per_period":300}
        r=self.run_gate(); self.assertEqual(r.returncode,0,r.stderr); self.assertIn('700',r.stdout)

class ArchitectureGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.file=Path(self.tmp.name)/'adr.json'
        self.data={"schema_version":"1.0","adr_id":"ADR-1","title":"Identity architecture","scope":"multi-app identity","context":"three business apps need SSO","constraints":["existing IdP"],"quality_attributes":["security","availability"],
          "options":[{"id":"local","summary":"local auth"},{"id":"oidc","summary":"OIDC with enterprise IdP"}],"selected_option_id":"oidc","rationale":"reuse enterprise identity","tradeoffs":["IdP dependency"],
          "security":{"identity_strategy":"oidc_sso","identity_provider":"existing corporate IdP","authorization":"per-app RBAC","secrets":"managed","audit":"login and role changes"},
          "operations":{"deployment":"container","observability":"traces and logs","backup_recovery":"tested backups"},"data":{"database":"PostgreSQL","consistency":"transactional"},"migration":{"steps":["pilot one app"],"rollback":["restore local auth route"]},"evidence":[{"source_ref":"OIDC-Core-1.0","finding":"standard protocol provides federated identity"}],"status":"accepted","accepted_by":"product-owner","approval_reference":"decision-1"}
    def tearDown(self): self.tmp.cleanup()
    def run_gate(self,phase='accepted'):
        self.file.write_text(json.dumps(self.data),encoding='utf-8'); return run('architecture_decision_gate.py','--adr',self.file,'--phase',phase)
    def test_accepted_adr_passes(self): self.assertEqual(self.run_gate().returncode,0)
    def test_ai_cannot_accept_adr(self):
        self.data['accepted_by']='assistant'; r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('human',r.stderr)
    def test_selected_option_must_exist(self):
        self.data['selected_option_id']='missing'; r=self.run_gate(); self.assertEqual(r.returncode,1)
    def test_oidc_requires_identity_provider(self):
        self.data['security'].pop('identity_provider'); r=self.run_gate(); self.assertEqual(r.returncode,1); self.assertIn('identity_provider',r.stderr)

class EvidenceVerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/'reports').mkdir(); (self.root/'dist').mkdir()
        (self.root/'reports'/'unit.txt').write_text('unit passed')
        (self.root/'dist'/'app.zip').write_bytes(b'release artifact')
        sha=hashlib.sha256((self.root/'dist'/'app.zip').read_bytes()).hexdigest()
        self.data={"schema_version":"1.0","release_claim":"released","artifact_path":"dist/app.zip","artifact_sha256":sha,
          "checks":{"unit":{"status":"passed","evidence":"reports/unit.txt"},"browser":{"status":"passed","evidence":"https://example.com/run/1"}}}
        self.file=self.root/'release.json'
    def tearDown(self): self.tmp.cleanup()
    def run_gate(self):
        self.file.write_text(json.dumps(self.data),encoding='utf-8'); return run('verify_release_evidence.py','--manifest','release.json','--root',self.root)
    def test_existing_evidence_and_artifact_hash_pass(self): self.assertEqual(self.run_gate().returncode,0)
    def test_missing_local_evidence_blocks(self):
        self.data['checks']['unit']['evidence']='reports/missing.txt'; r=self.run_gate(); self.assertEqual(r.returncode,1)
    def test_artifact_hash_mismatch_blocks(self):
        self.data['artifact_sha256']='0'*64; r=self.run_gate(); self.assertEqual(r.returncode,1)
    def test_path_traversal_blocks(self):
        self.data['checks']['unit']['evidence']='../outside.txt'; r=self.run_gate(); self.assertEqual(r.returncode,1)


class UIPolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/'src'/'pages').mkdir(parents=True); git(self.root,'init','-q'); git(self.root,'config','user.email','test@example.com'); git(self.root,'config','user.name','Test')
        (self.root/'src'/'pages'/'page.tsx').write_text('export const Page = () => <main />;')
        git(self.root,'add','.'); git(self.root,'commit','-qm','base'); self.base=git(self.root,'rev-parse','HEAD')
        (self.root/'policy.json').write_text(json.dumps({"schema_version":"1.0","ui_paths":["src/**/*.tsx"],"design_manifest":".product-assets/ui-design-manifest.json"}),encoding='utf-8')
    def tearDown(self): self.tmp.cleanup()
    def gate(self):
        return run('check_ui_design.py','--manifest','.product-assets/ui-design-manifest.json','--policy','policy.json','--base',self.base,'--root',self.root,'--phase','implement',cwd=self.root)
    def test_ui_change_without_manifest_blocks(self):
        (self.root/'src'/'pages'/'page.tsx').write_text('export const Page = () => <main><h1>New</h1></main>;')
        r=self.gate(); self.assertEqual(r.returncode,1); self.assertIn('manifest is missing',r.stderr)
    def test_backend_only_change_does_not_require_ui_design(self):
        (self.root/'server.py').write_text('print(1)')
        r=self.gate(); self.assertEqual(r.returncode,0,r.stderr)

if __name__=='__main__': unittest.main()
