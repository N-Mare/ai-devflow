import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

class Lifecycle(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.path=Path(td.name)
        self.cli_path=Path(__file__).resolve().parents[1]/"devflow.py"
        self.guide=self.path/"AGENTS.md"
        self.guide.write_bytes(b"existing instructions")
        self.skill=self.path/".agents/skills/dev-flow/SKILL.md"
    def runcli(self,*args,ok=True):
        p=subprocess.run([sys.executable,"-B",str(self.cli_path),"--project",str(self.path),*args],
                         capture_output=True,encoding="utf-8",timeout=50)
        self.assertEqual(p.returncode==0,ok,p.stdout+p.stderr)
        return json.loads(p.stdout)

    def approved(self,action,*extra):
        preview=self.runcli("preview","--operation",action,*extra)
        return self.runcli(action,*extra,"--confirm",preview["fingerprint"])

    def test_full_lifecycle(self):
        self.runcli("install",ok=False)
        self.assertEqual([self.guide],list(self.path.iterdir()))
        self.approved("install")
        self.assertTrue(self.skill.is_file())
        self.assertEqual(self.runcli("verify")["result"],"VERIFIED")
        self.assertEqual(self.runcli("preview","--operation","update")["changes"],[])
        ref=self.approved("backup")["snapshot"]
        self.approved("uninstall")
        self.assertFalse(self.skill.exists())
        self.approved("rollback","--snapshot",ref)
        self.assertTrue(self.skill.is_file())
        self.assertEqual(self.guide.read_bytes(),b"existing instructions")
        self.assertEqual(self.runcli("verify")["result"],"VERIFIED")

    def test_conflict_and_unapproved(self):
        p=self.runcli("preview")
        self.skill.parent.mkdir(parents=True)
        self.skill.write_bytes(b"mine")
        self.runcli("install","--confirm",p["fingerprint"],ok=False)
        self.assertEqual(self.skill.read_bytes(),b"mine")

    def test_protect_after_install(self):
        self.approved("install")
        self.skill.write_bytes(b"user")
        for action in ("uninstall","update"):
            self.runcli("preview","--operation",action,ok=False)
        self.assertEqual(self.skill.read_bytes(),b"user")

    def test_tampered_manifest(self):
        self.approved("install")
        path=self.path/".devflow-managed/manifest.json"
        obj=json.loads(path.read_text())
        obj["files"]["../test"]=("a"*64)
        path.write_text(json.dumps(obj))
        self.runcli("preview","--operation","uninstall",ok=False)
        self.assertTrue(self.skill.exists())
