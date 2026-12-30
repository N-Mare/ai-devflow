import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TestOrganizerCommands(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.cwd = Path(sandbox.name)
        self.root = self.cwd / "devflow-demo-files"
        self.call("seed")

    def call(self, *args, ok=True):
        proc = subprocess.run([sys.executable, "-X", "utf8", "-B",
                               str(Path(__file__).with_name("organizer.py").resolve()), *args],
                              cwd=self.cwd, text=True, encoding="utf-8",
                              capture_output=True, timeout=12)
        self.assertEqual(proc.returncode, 0 if ok else 2, proc.stderr)
        return proc.stdout

    def test_preview_does_not_move_anything(self):
        preview = self.call("preview")
        self.assertIn("文稿/札记.md", preview)
        self.assertIn("表格/清单.csv", preview)
        self.assertTrue((self.root / "札记.md").is_file())
        self.assertFalse((self.root / "文稿").exists())

    def test_reversible_only_after_confirmation(self):
        self.call("apply", ok=False)
        self.assertTrue((self.root / "书单.txt").is_file())
        self.call("apply", "--confirm")
        self.assertEqual((self.root / "文稿/书单.txt").read_text(encoding="utf-8"),
                         "月亮与六便士\n瓦尔登湖\n")
        self.call("undo", ok=False)
        self.assertFalse((self.root / "书单.txt").exists())
        self.call("undo", "--confirm")
        self.assertFalse((self.root / "文稿/书单.txt").exists())
        self.assertTrue((self.root / "书单.txt").is_file())

    def test_conflict_stops_before_first_move(self):
        collision = self.root / "记录/采集.log"
        collision.parent.mkdir()
        collision.write_text("留在原处", encoding="utf-8")
        self.call("apply", "--confirm", ok=False)
        self.assertTrue((self.root / "札记.md").is_file())
        self.assertEqual(collision.read_text(encoding="utf-8"), "留在原处")

    def test_modified_demo_and_unknown_files_are_untouched(self):
        self.call("seed", ok=False)
        (self.root / "书单.txt").write_bytes(b"changed")
        extra = self.root / "other.txt"
        extra.write_bytes(b"unrelated")
        self.call("apply", "--confirm", ok=False)
        self.assertEqual((self.root / "书单.txt").read_bytes(), b"changed")
        self.assertEqual(extra.read_bytes(), b"unrelated")

    def test_no_marker_no_changes(self):
        (self.root / ".devflow-fixture").unlink()
        self.call("apply", "--confirm", ok=False)
        self.assertTrue((self.root / "书单.txt").is_file())

    def test_reject_replacement_by_hard_link(self):
        original = self.root / "书单.txt"
        try:
            os.link(original, self.cwd / "linked.txt")
        except OSError:
            self.skipTest("磁盘不支持创建硬链接")
        self.call("apply", "--confirm", ok=False)
        self.assertTrue(original.exists())


if __name__ == "__main__":
    unittest.main()
