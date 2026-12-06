import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PackageTests(unittest.TestCase):
 def test_skill_frontmatter(self):
  text=(ROOT/'SKILL.md').read_text(encoding='utf-8')
  self.assertTrue(text.startswith('---\nname: universal-product-development-guard\n'))
  self.assertIn('description:',text)
 def test_required_references_exist(self):
  for p in ['references/v1.4-module-map.md','references/ui-copy-governance.md','references/implementation-workflow.md','references/change-scope-governance.md','references/evidence-and-release.md','references/real-case-index.md']:
   self.assertTrue((ROOT/p).is_file(),p)
 def test_real_case_sources_are_not_empty(self):
  t=(ROOT/'references/real-case-index.md').read_text(encoding='utf-8')
  for s in ['2026-10-16','2026-11-05','OPC/issues/27','OPC/pull/66','OPC/pull/68']:
   self.assertIn(s,t)
 def test_v11_references_scripts_and_templates_exist(self):
  for p in ['references/image-first-ui-design.md','references/change-impact-analysis.md','references/business-validation-engine.md','references/architecture-decision-engine.md','references/evidence-integrity-engine.md','references/engine-usage.md','scripts/check_ui_design.py','scripts/change_impact_gate.py','scripts/business_validation_gate.py','scripts/architecture_decision_gate.py','scripts/verify_release_evidence.py','scripts/capture_ui_review.mjs','templates/ui-design-manifest.example.json','templates/impact-map.example.json','templates/business-case.example.json','templates/architecture-decision.example.json']:
   self.assertTrue((ROOT/p).is_file(),p)
 def test_image_first_design_is_mandatory_for_substantial_ui(self):
  t=(ROOT/'SKILL.md').read_text(encoding='utf-8')
  self.assertIn('Image-first UI design',t)
  self.assertIn('wait for approval',t)
if __name__=='__main__': unittest.main()
