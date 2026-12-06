import subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
SCRIPT=ROOT/'skills'/'universal-product-development-guard'/'scripts'/'install_skill.py'

class InstallTests(unittest.TestCase):
    def test_installs_skill_and_matching_model_for_codex(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp); repo.mkdir(exist_ok=True)
            result=subprocess.run([sys.executable,str(SCRIPT),'--repo',str(repo),'--target','codex'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            dest=repo/'.agents'/'skills'/'universal-product-development-guard'
            self.assertTrue((dest/'SKILL.md').is_file())
            self.assertTrue((dest/'references'/'model'/'module_manifest.json').is_file())
            self.assertTrue((dest/'references'/'model'/'01-商业价值分析'/'README.md').is_file())

    def test_existing_installation_requires_explicit_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp); dest=repo/'.claude'/'skills'/'universal-product-development-guard'
            dest.mkdir(parents=True); (dest/'keep.txt').write_text('old','utf-8')
            blocked=subprocess.run([sys.executable,str(SCRIPT),'--repo',str(repo),'--target','claude'],capture_output=True,text=True)
            self.assertEqual(blocked.returncode,1)
            self.assertTrue((dest/'keep.txt').exists())
            replaced=subprocess.run([sys.executable,str(SCRIPT),'--repo',str(repo),'--target','claude','--replace'],capture_output=True,text=True)
            self.assertEqual(replaced.returncode,0,replaced.stderr)
            self.assertTrue((dest/'SKILL.md').exists())
            self.assertTrue((dest/'references'/'model'/'module_manifest.json').exists())
            self.assertFalse((dest/'keep.txt').exists())

if __name__=='__main__': unittest.main()
