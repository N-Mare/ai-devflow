"""Black-box acceptance tests. Each case gets an empty, private project."""
import json
import subprocess
import tempfile
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class Project(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(prefix="devflow case ")
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.db = self.root / "docs/plans/state/tasks.json"

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-B", str(ROOT / "devflow.py"), "--project",
                            str(self.root), *args], capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(p.returncode == 0, ok, str(args)+" "+p.stdout+p.stderr)
        return json.loads(p.stdout)

    def add(self, task, path, *extra, ok=True):
        return self.cli("add",task,"编辑器交付 "+task,"--scope",path,"--accept","失败时内容仍在",
                        "--requirement","REQ-001",*extra,ok=ok)

    def test_no_user_files_changed_on_init(self):
        guide=self.root/"AGENTS.md"
        guide.write_bytes(b"custom")
        self.cli("init","--level","professional")
        self.add("T1","editor")
        self.cli("init")
        self.assertEqual(guide.read_bytes(),b"custom")
        self.assertEqual(len(self.cli("status")["tasks"]),1)
        self.assertEqual(self.cli("status")["level"],"professional")

    def test_missing_dependency_and_path_escape(self):
        self.cli("init")
        self.add("T1","src","--after","MISSING",ok=False)
        self.add("T2","../outside",ok=False)
        self.assertEqual(self.cli("status")["tasks"],[])

    def test_detect_cycle_after_manual_edit(self):
        self.cli("init")
        self.add("T1","src")
        self.add("T2","docs","--after","T1")
        data=json.loads(self.db.read_text(encoding="utf-8"))
        data["tasks"][0]["after"]=["T2"]
        self.db.write_text(json.dumps(data),encoding="utf-8")
        self.cli("validate-tasks",ok=False)

    def test_resource_contention_and_priority(self):
        self.cli("init")
        self.add("A","src")
        self.add("B","src/api","--priority","P0")
        self.add("C","tests")
        self.add("D","other","--after","B")
        self.assertEqual(self.cli("ready")["selected"],["B","C"])
        self.cli("move","B","in-progress","--agent","backend")
        self.cli("move","D","in-progress","--agent","dev",ok=False)
        self.cli("move","A","in-progress","--agent","dev",ok=False)
        self.assertEqual(self.cli("ready")["selected"],["C"])

    def test_acceptance_and_release_of_dependent_task(self):
        self.cli("init")
        self.add("A","src")
        self.add("B","src","--after","A")
        self.cli("move","A","in-progress","--agent","dev")
        self.cli("move","A","done",ok=False)
        self.cli("move","A","review")
        self.cli("move","A","testing","--review-result","PASS","--note","复验通过")
        self.cli("move","A","done",ok=False)
        self.cli("move","A","done","--test-result","PASS","--evidence","missing.md",ok=False)
        (self.root/"result.md").write_text("verified simulated test",encoding="utf-8")
        self.cli("move","A","done","--test-result","PASS","--evidence","result.md")
        self.assertEqual(self.cli("ready")["selected"],["B"])
        self.assertIn("50%",(self.root/".ai/PROGRESS.md").read_text(encoding="utf-8"))

    def test_checkpoint_content_hash(self):
        self.cli("init")
        f=self.root/"example.py"
        f.write_bytes(b"a=0")
        self.cli("checkpoint","--next","检查保存失败")
        self.assertEqual(self.cli("resume-check")["result"],"MATCH")
        f.write_bytes(b"a=1")
        self.assertEqual(self.cli("resume-check",ok=False)["result"],"DRIFT")
        self.assertEqual(f.read_bytes(),b"a=1")

    def test_read_only_route(self):
        self.assertEqual(self.cli("route","只分析这个项目，不修改")["mode"],"analyze")
        self.assertEqual(self.cli("route","继续上次开发")["mode"],"resume")
        self.assertEqual(self.cli("route","修复这个 Bug")["mode"],"debug")
        self.assertEqual(self.cli("route","打包软件")["mode"],"release")
        self.assertFalse(self.db.exists())

    def test_handoff_route_and_clear_status(self):
        self.assertEqual(self.cli("route","在空项目中登记任务并准备下次交接")["skills"],
                         ["dev-init","dev-plan","dev-context"])
        self.assertEqual(self.cli("route","只读分析，任务交接")["mode"],"analyze")
        created=self.cli("init")["created"]
        self.assertEqual(set(created),{p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()})
        self.add("A","a")
        self.add("B","b","--after","A")
        self.assertEqual(self.cli("status")["dispatch"]["selected"],["A"])
        self.assertIn("前置任务未完成",(self.root/".ai/PROGRESS.md").read_text(encoding="utf-8"))

    def test_no_implicit_approval(self):
        for action in ("install-deps","push","publish","production","force-push","unknown"):
            self.cli("gate",action,ok=False)
        self.cli("gate","write","--mode","analyze",ok=False)
        self.assertEqual(self.cli("gate","read")["result"],"ALLOW")
        self.assertEqual(list(self.root.iterdir()),[])

    def test_git_preserves_staged_and_untracked(self):
        import shutil
        if not shutil.which("git"): self.skipTest("no git")
        def git(*args):
            return subprocess.check_output(["git","-C",str(self.root),*args],stderr=subprocess.PIPE)
        git("init","-q")
        f=self.root/"mine.txt"
        f.write_bytes(b"stage")
        git("add","mine.txt")
        f.write_bytes(b"uncommitted change")
        (self.root/"extra").write_bytes(b"user")
        prior=git("status","--porcelain")
        result=self.cli("git-preflight")
        self.assertTrue(result["dirty"])
        self.assertEqual(git("status","--porcelain"),prior)
        self.assertEqual(git("show",":mine.txt"),b"stage")
        self.assertEqual(f.read_bytes(),b"uncommitted change")
        self.cli("init")
        self.cli("checkpoint","--next","检测暂存")
        f.write_bytes(b"a different stage")
        git("add","mine.txt")
        f.write_bytes(b"uncommitted change")
        self.assertIn("git",self.cli("resume-check",ok=False)["flags"])

    def test_paused_does_not_finish(self):
        self.cli("init")
        self.add("A","a")
        self.cli("move","A","in-progress","--agent","developer")
        self.cli("stage","paused")
        self.cli("move","A","review",ok=False)
        self.cli("stage","implementing")
        self.cli("move","A","review")
        self.cli("move","A","testing","--review-result","PASS","--note","reviewed")
        for f in ("docs/plans/state/tasks.json",".ai/PROGRESS.md","docs/plans/state/execution.jsonl"):
            self.cli("move","A","done","--test-result","PASS","--evidence",f,ok=False)
        (self.root/"proof.txt").write_bytes(b"proof")
        self.cli("move","A","done","--test-result","PASS","--evidence","proof.txt")
        self.cli("stage","completed")
        self.add("B","b",ok=False)
        self.cli("move","A","reopened","--note","reason",ok=False)
        self.cli("validate-tasks")

    def test_review_and_qa_gates(self):
        self.cli("init")
        self.add("T1","src")
        self.cli("move","T1","in-progress","--agent","developer")
        self.cli("move","T1","review")
        self.cli("move","T1","testing","--note","尚未审核",ok=False)
        for verdict in ("CHANGES_REQUESTED","UNVERIFIED","BLOCKED","NEEDS_DECISION"):
            self.cli("move","T1","testing","--review-result",verdict,"--note","未通过",ok=False)
        self.assertEqual(self.cli("status")["tasks"][0]["status"],"review")
        self.cli("move","T1","testing","--review-result","PASS_WITH_NOTES","--note","可选建议")
        (self.root/"qa.md").write_text("failed")
        self.cli("move","T1","done","--test-result","FAIL","--evidence","qa.md",ok=False)
        self.cli("move","T1","done","--evidence","qa.md",ok=False)
        self.cli("move","T1","in-progress","--agent","dev")
        self.assertNotIn("review_result",self.cli("status")["tasks"][0])

    def test_explicit_modes_and_limits(self):
        for mode in ("auto","guided","plan","analyze","review","debug","resume","release"):
            self.assertEqual(self.cli("route","$dev-flow "+mode)["mode"],mode)
        self.assertEqual(self.cli("route","只做计划，继续开发前先出方案")["mode"],"plan")
        self.assertEqual(self.cli("route","继续开发前只读核对")["mode"],"analyze")
        self.assertTrue(self.cli("route","今天天气如何")["clarify"])
        self.assertEqual(self.cli("route","建立任务，先实现一个函数，测试通过后暂停交接")["skills"],
                         ["dev-plan","dev-implement","dev-review","dev-qa","dev-context"])
        self.assertEqual(self.cli("route","请接着上次进度，先只读核对现场并汇报")["skills"],
                         ["dev-context","dev-status"])

    def test_manual_memory_and_evidence_change(self):
        self.cli("init")
        self.add("A","src")
        self.cli("move","A","in-progress","--agent","dev")
        self.cli("move","A","review")
        self.cli("move","A","testing","--review-result","PASS","--note","已复验")
        proof=self.root/"result.log"
        proof.write_bytes(b"ok")
        self.cli("move","A","done","--test-result","PASS","--evidence","result.log")
        self.cli("checkpoint","--next","check")
        (self.root/".ai/MEMORY.md").write_bytes(b"new context")
        proof.write_bytes(b"edited")
        drift=self.cli("resume-check",ok=False)
        self.assertIn("evidence",drift["flags"])
        self.assertIn(".ai/MEMORY.md",drift["changed"])
        for cmd in ("status","progress","validate-tasks","ready"):
            self.cli(cmd,ok=False)

if __name__ == "__main__":
    unittest.main()
