"""Run each bundled example through an isolated, project-local DevFlow installation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def exercise(example, level, requirement, acceptance):
    with tempfile.TemporaryDirectory(prefix="flow-") as tmp:
        project = Path(tmp).resolve()
        entry = ROOT / "devflow.py"

        def cli(*args):
            proc = subprocess.run([sys.executable, "-B", "-S", str(entry), "--project", str(project), *args],
                                  capture_output=True, encoding="utf-8", timeout=60)
            require(proc.returncode == 0, proc.stdout + proc.stderr)
            return json.loads(proc.stdout)

        # The only mutation target is the new temporary project.
        fingerprint = cli("preview")["fingerprint"]
        cli("install", "--confirm", fingerprint)
        require(cli("verify")["result"] == "VERIFIED", "install")
        entry = project / ".agents/skills/dev-flow/scripts/devflow.py"
        cli("init", "--level", level, "--name", example)
        cli("add", "T1", "复验示例", "--scope", "app", "--requirement", requirement, "--accept", acceptance)
        cli("add", "T2", "汇总证据", "--scope", "summary", "--after", "T1",
            "--requirement", requirement, "--accept", "可从记录定位一次完整测试")
        require(cli("ready")["selected"] == ["T1"], "unexpected dispatch")
        cli("stage", "implementing")
        cli("move", "T1", "in-progress", "--agent", "developer")
        app = project / "app"
        app.mkdir()
        for src in (ROOT / "examples" / example).iterdir():
            if src.is_file() and src.suffix in (".js", ".css", ".html", ".svg", ".py", ".md"):
                shutil.copyfile(src, app / src.name)
        cli("stage", "paused")
        cli("checkpoint", "--next", "核对副本，继续验收")
        require(cli("resume-check")["result"] == "MATCH", "checkpoint mismatch")
        require(cli("ready")["selected"] == [], "pause failed")
        cli("stage", "reviewing")
        cli("move", "T1", "review")
        # A controlled fixture exercises state transitions. It does not certify code review.
        require((app / ("test_" + example + ".py")).is_file(), "test entry missing")
        cli("move", "T1", "testing", "--review-result", "PASS", "--note", "演练输入，仅检查测试入口")
        cli("stage", "testing")
        proc = subprocess.run([sys.executable, "-X", "utf8", "-B", "-S", "-m", "unittest", "discover", "-s", "app", "-v"],
                              cwd=project, capture_output=True, encoding="utf-8", timeout=90)
        result = proc.stdout + proc.stderr
        require(proc.returncode == 0 and "Ran 0 tests" not in result and result.rstrip().endswith("OK"), result)
        (project / "result.txt").write_bytes(result.encode())
        cli("move", "T1", "done", "--test-result", "PASS", "--evidence", "result.txt")
        require(cli("ready")["selected"] == ["T2"], "dependency not released")
        cli("validate-tasks")
        require(cli("progress")["ratio"] == "50%", "unexpected progress")
        print(example, level, "installed / pause / MATCH / tests passed / T2 ready")


if __name__ == "__main__":
    exercise("organizer", "lite", "O1-O6", "预览无写入，整理可撤销，冲突时保留原件")
    exercise("notes", "professional", "N1-N7", "重启可读，拒绝过期修改，导入失败时保留原库")
