import json
from pathlib import Path
import tempfile
import threading
import unittest
from http.client import HTTPConnection

from app import make_server


class TestNotesHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.start()
        self.addCleanup(self.stop)

    def start(self):
        self.server = make_server(Path(self.tmp.name) / "test.sqlite3", port=0, demo=False)
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.thread.join(timeout=5)
        self.server.server_close()

    def call(self, method="GET", path="/api/notes", data=None, status=200, extra=None):
        client = HTTPConnection(*self.server.server_address, timeout=5)
        headers = {"Content-Type": "application/json", "X-Notebook": "1"}
        headers.update(extra or {})
        body = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
        try:
            client.request(method, path, body, headers)
            response = client.getresponse()
            result = json.loads(response.read())
            self.assertEqual(response.status, status, result)
            return result
        finally:
            client.close()

    def create(self):
        return self.call("POST", data={"title": "山河", "body": "今日阳光很好 🌲",
                                      "tags": ["风光", "旅行", "风光"]}, status=201)

    def test_create_persists_across_restart(self):
        self.assertEqual(self.call(), [])
        self.create()
        self.stop()
        self.start()
        record, = self.call()
        self.assertEqual(record["body"], "今日阳光很好 🌲")
        self.assertEqual(record["tags"], ["风光", "旅行"])

    def test_edit_conflicts_and_delete(self):
        note = self.create()
        endpoint = "/api/notes/" + str(note["id"])
        step = self.call("PUT", endpoint, {**note, "body": "下雨了"})
        self.call("PUT", endpoint, note, 409)
        self.call("DELETE", endpoint, note, 409)
        self.assertEqual(self.call()[0]["body"], "下雨了")
        self.call("DELETE", endpoint, step)
        self.assertEqual(self.call(), [])
        self.call("DELETE", endpoint, step, 404)

    def test_checked_import_is_atomic_and_export_can_restore(self):
        saved = self.create()
        backup = self.call(path="/api/export")
        self.call("POST", "/api/import", {"version": 1, "notes": [saved, {"title": ""}]}, 400)
        self.assertEqual(len(self.call()), 1)
        self.call("DELETE", "/api/notes/" + str(saved["id"]), saved)
        self.assertEqual(self.call("POST", "/api/import", backup), {"inserted": 1})
        self.assertEqual(self.call()[0]["body"], "今日阳光很好 🌲")
        self.assertEqual(self.call("POST", "/api/import", backup), {"inserted": 0})

    def test_reject_foreign_origins_hosts_and_bad_content(self):
        data = {"title": "A", "body": "B", "tags": []}
        for headers in ({"Origin": "https://outside.invalid"}, {"Host": "outside.invalid"},
                        {"X-Notebook": ""}, {"Content-Type": "text/plain"}):
            self.call("POST", data=data, extra=headers, status=403)
        self.assertEqual(self.call(), [])

    def test_validation_leaves_original_intact(self):
        saved = self.create()
        for edit in ({"title": "    "}, {"body": "x"*100001}, {"tags": ["1,2"]}, {"tags": ["a"]*13}):
            self.call("PUT", "/api/notes/" + str(saved["id"]), {**saved, **edit}, status=400)
        self.assertEqual(self.call(), [saved])

    def test_no_filesystem_browsing(self):
        for path in ("/../app.py", "/test.sqlite3", "/%2e%2e/app.py", "/app.py"):
            self.call(path=path, status=404)

    def test_search_content_title_or_tag(self):
        from urllib.parse import quote
        self.create()
        self.call("POST", data={"title": "Tea", "body": "青山", "tags": ["风光"]}, status=201)
        for phrase, count in (("TEA", 1), ("风光", 2), ("阳光", 1), ("%", 0)):
            self.assertEqual(len(self.call(path="/api/notes?q=" + quote(phrase))), count)


if __name__ == "__main__":
    unittest.main()
