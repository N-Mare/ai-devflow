import json
from pathlib import Path
import tempfile
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/dev-flow/scripts"))
import manage

class Recovery(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name).resolve()

    def call(self,cmd):
        a=SimpleNamespace(cmd="preview",scope="project",operation=cmd,snapshot="",confirm="")
        preview=manage.manage(self.root,a)
        a.cmd=cmd
        a.confirm=preview["fingerprint"]
        return manage.manage(self.root,a)

    def interrupt(self,action):
        old=manage.atomic
        def stop(p,*args,**kw):
            old(p,*args,**kw)
            if p.relative_to(self.root).parts[0]==".agents":
                raise KeyboardInterrupt
        with patch.object(manage,"atomic",stop), self.assertRaises(KeyboardInterrupt):
            self.call(action)
        self.assertTrue((self.root/".devflow-managed/pending.json").exists())

    def test_partial_install(self):
        self.interrupt("install")
        self.assertEqual(self.call("recover")["result"],"RECOVERED")
        self.call("install")

    def test_partial_update(self):
        self.call("install")
        source=manage.payload()
        key=".agents/skills/dev-flow/SKILL.md"
        original=source[key]
        source[key]=b"changed-payload"
        with patch.object(manage,"payload",return_value=source):
            self.interrupt("update")
        self.assertNotEqual((self.root/key).read_bytes(),original)
        self.call("recover")
        self.assertEqual((self.root/key).read_bytes(),original)

    def test_changed_file_after_interruption(self):
        self.interrupt("install")
        changed=next(p for p in (self.root/".agents").rglob("*") if p.is_file())
        changed.write_bytes(b"user change")
        with self.assertRaises((ValueError,KeyError)):
            self.call("recover")
        self.assertEqual(changed.read_bytes(),b"user change")

    def test_upgrade_and_exact_rollback(self):
        self.call("install")
        source=manage.payload()
        key=".agents/skills/dev-flow/SKILL.md"
        original=source[key]
        source[key]=original+b"\nnew revision\n"
        with patch.object(manage,"payload",return_value=source):
            result=self.call("update")
            self.assertEqual(result["changed"],1)
            self.assertEqual((self.root/key).read_bytes(),source[key])
        a=SimpleNamespace(cmd="preview",scope="project",operation="rollback",snapshot=result["snapshot"],confirm="")
        a.confirm=manage.manage(self.root,a)["fingerprint"]
        a.cmd="rollback"
        self.assertEqual(manage.manage(self.root,a)["changed"],1)
        self.assertEqual((self.root/key).read_bytes(),original)
        self.assertEqual(self.call("install")["result"],"UNCHANGED")

    def test_no_tools(self):
        import flowstate
        with patch("shutil.which",return_value=None):
            self.assertEqual(flowstate.preflight(self.root),{"repository":False,"available":False})

    def test_personal_duplicates_in_isolated_home(self):
        path=self.root/".codex/skills/dev-flow/SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"prior skill")
        a=SimpleNamespace(cmd="preview",scope="user",operation="install",snapshot="",confirm="")
        with patch.object(Path,"home",return_value=self.root),patch.dict("os.environ",{"CODEX_HOME":str(self.root/".codex")}):
            plan=manage.manage(self.root,a)
        self.assertEqual(plan["result"],"CONFLICT")
        self.assertNotIn("fingerprint",plan)
        self.assertEqual(path.read_bytes(),b"prior skill")
        self.assertFalse((self.root/".agents").exists())
