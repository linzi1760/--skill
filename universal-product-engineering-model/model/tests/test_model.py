from pathlib import Path
import json, re, hashlib, unittest

ROOT = Path(__file__).resolve().parents[1]

class ModelValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT/'module_manifest.json').read_text(encoding='utf-8'))
        cls.sources = json.loads((ROOT/'10-公开案例与证据'/'source_registry.json').read_text(encoding='utf-8'))['sources']
        cls.assets = json.loads((ROOT/'asset_registry_v1.4.json').read_text(encoding='utf-8'))

    def test_module_ids_and_paths_are_unique(self):
        ids=[m['id'] for m in self.manifest['modules']]
        paths=[m['path'] for m in self.manifest['modules']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(paths),len(set(paths)))

    def test_domain_and_module_counts(self):
        self.assertEqual(len(self.manifest['domains']), 9)
        self.assertGreaterEqual(len(self.manifest['modules']), 60)

    def test_every_module_is_standalone(self):
        required = ['模块职责','设计对象与内部结构','设计方法','固定约束与可配置项','设计与实现产物','验收方法','真实历史案例与来源依据','完成判定']
        forbidden = ['跨模块关联','参见其他模块','见其他章节','引用其他段落','请阅读其他模块']
        for m in self.manifest['modules']:
            p = ROOT/m['path']
            self.assertTrue(p.exists(), m['id'])
            text = p.read_text(encoding='utf-8')
            for term in required: self.assertIn(term, text, m['id'])
            for term in forbidden: self.assertNotIn(term, text, m['id'])
            self.assertGreater(len(text), 1800, m['id'])

    def test_case_sources_have_claim_boundaries(self):
        for m in self.manifest['modules']:
            text = (ROOT/m['path']).read_text(encoding='utf-8')
            case = text.split('## 7. 真实历史案例与来源依据',1)[1].split('## 8.',1)[0]
            if '暂无可公开且可追溯' not in case:
                self.assertIn('来源定位：', case, m['id'])
                self.assertIn('能够证明：', case, m['id'])
                self.assertIn('不能证明：', case, m['id'])

    def test_source_registry_completeness(self):
        for sid, s in self.sources.items():
            for field in ['title','project','date','source','locator','proves','does_not_prove','evidence_type']:
                self.assertTrue(s.get(field), f'{sid}:{field}')

    def test_asset_count_and_baseline_preservation(self):
        self.assertEqual(self.assets['original_asset_count'], 223)
        self.assertEqual(self.assets['v1_3_new_asset_count'], 17)
        self.assertEqual(self.assets['v1_4_new_asset_count'], 6)
        self.assertEqual(self.assets['total_asset_count'], 246)
        self.assertTrue((ROOT/'90-历史版本'/'V1.3原始223项资产索引.json').exists())
        self.assertTrue((ROOT/'90-历史版本'/'V1.3原始17项新增资产注册表.json').exists())

    def test_frontend_design_is_open_and_has_fixed_quality_baselines(self):
        text = (ROOT/'11-成熟标准与技术参考'/'02-前端开放设计与固定参数.md').read_text(encoding='utf-8')
        for term in ['不复制某个参考样例','WCAG 2.2 AA','4.5:1','3:1','24×24 CSS px','200%','320 CSS px','可配置','LCP≤2.5秒','INP≤200毫秒','CLS≤0.1']:
            self.assertIn(term, text)
        self.assertNotRegex(text, r'#[0-9A-Fa-f]{6}')

    def test_backend_framework_and_sso_guides_exist(self):
        text = (ROOT/'11-成熟标准与技术参考'/'01-成熟后端架构与框架选型.md').read_text(encoding='utf-8')
        for term in ['模块化单体','Spring Boot','ASP.NET Core','FastAPI','NestJS','Keycloak','OIDC','SAML','PKCE','RFC 9700','Temporal','Flowable']:
            self.assertIn(term, text)
        sso = (ROOT/'07-安全与权限'/'02-单点登录与身份联邦.md').read_text(encoding='utf-8')
        self.assertIn('暂无可公开且可追溯的真实历史案例', sso)
        self.assertIn('Authorization Code + PKCE', sso)

    def test_local_markdown_links_resolve(self):
        broken=[]
        for p in ROOT.rglob('*.md'):
            if '90-历史版本' in str(p): continue
            text=p.read_text(encoding='utf-8')
            for link in re.findall(r'\]\(([^)]+\.md)\)', text):
                if '://' in link: continue
                if not (p.parent/link).resolve().exists(): broken.append((str(p),link))
        self.assertEqual(broken, [])

    def test_public_release_contains_only_public_case_sources(self):
        allowed = {'SRC-08', 'SRC-09', 'SRC-10'}
        self.assertEqual(set(self.sources.keys()), allowed)
        for m in self.manifest['modules']:
            self.assertTrue(set(m.get('caseSources', [])).issubset(allowed), m['id'])
        for p in ROOT.rglob('*.md'):
            text = p.read_text(encoding='utf-8')
            for forbidden in ['FlowKit', '英英超市', '海油财务', '星季', 'AiSort', '提示词优化器', 'Agent凭据中心']:
                self.assertNotIn(forbidden, text, str(p))

    def test_no_synthetic_business_numbers_as_case_examples(self):
        business = ROOT/'01-商业价值分析'
        text='\n'.join(p.read_text(encoding='utf-8') for p in business.glob('*.md'))
        self.assertNotIn('默认客户数', text)
        self.assertNotIn('虚拟客户', text)
        self.assertNotIn('假设客户收入', text)
        self.assertIn('不得预置虚构客户数据', text)

if __name__ == '__main__':
    unittest.main(verbosity=2)
