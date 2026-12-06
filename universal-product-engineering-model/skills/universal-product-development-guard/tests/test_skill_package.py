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
if __name__=='__main__': unittest.main()
