"""Local-only note service. Python 3.9+ standard library."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
MAX_BYTES = 4 * 1024 * 1024
DDL = """CREATE TABLE notes(
    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL,
    tags TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL)"""


class Problem(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


def values(item):
    if not isinstance(item, dict):
        raise Problem(400, "笔记应为一个对象")
    title, body, tags = item.get("title"), item.get("body"), item.get("tags")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 120:
        raise Problem(400, "请输入 1 到 120 字的标题")
    if not isinstance(body, str) or len(body) > 100000:
        raise Problem(400, "正文最多可写 10 万字")
    if not isinstance(tags, list) or len(tags) > 12 or any(
        not isinstance(t, str) or not 1 <= len(t.strip()) <= 24 or any(c in t for c in ",，\r\n")
        for t in tags
    ):
        raise Problem(400, "最多 12 个标签，每个标签 1 到 24 字，以逗号分隔")
    labels = list(dict.fromkeys(t.strip() for t in tags))
    return title.strip(), body, json.dumps(labels, ensure_ascii=False), datetime.now(timezone.utc).isoformat()


def insert(db, item):
    return db.execute("INSERT INTO notes(title,body,tags,updated) VALUES (?,?,?,?)", values(item)).lastrowid


def read(row):
    return dict(row, tags=json.loads(row["tags"]))


def backup(db):
    keys = ("title", "body", "tags")
    return {"version": 1, "notes": [{k: row[k] for k in keys} for row in
            map(read, db.execute("SELECT title,body,tags FROM notes ORDER BY updated,id"))]}


def restore(db, data):
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("notes"), list):
        raise Problem(400, "请选择由本应用导出的版本 1 备份")
    items = data["notes"]
    if len(items) > 500:
        raise Problem(400, "单次导入上限为 500 篇")
    db.execute("BEGIN IMMEDIATE")
    count = 0
    for item in items:
        title, body, tags, stamp = values(item)
        duplicate = db.execute("SELECT 1 FROM notes WHERE title=? AND body=? AND tags=?",
                               (title, body, tags)).fetchone()
        if not duplicate:
            insert(db, item)
            count += 1
    return {"inserted": count}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # Avoid logging user-provided search strings.

    def send_bytes(self, status, raw, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def reply(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_bytes(status, raw, "application/json")

    def payload(self):
        try:
            n = int(self.headers.get("Content-Length", "-1"))
        except ValueError:
            n = -1
        if not 0 <= n <= MAX_BYTES:
            raise Problem(413, "单次提交最多 4 MiB")
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def route(self, db):
        url = urlsplit(self.path)
        if url.path == "/api/export" and self.command == "GET":
            return 200, backup(db)
        if url.path == "/api/import" and self.command == "POST":
            return 200, restore(db, self.payload())
        if url.path == "/api/notes":
            if self.command == "GET":
                query = parse_qs(url.query).get("q", [""])[0].strip().casefold()
                notes = map(read, db.execute("SELECT * FROM notes ORDER BY updated DESC, id DESC"))
                return 200, [note for note in notes if any(query in part.casefold()
                             for part in [note["title"], note["body"], *note["tags"]])]
            if self.command == "POST":
                key = insert(db, self.payload())
                return 201, read(db.execute("SELECT * FROM notes WHERE id=?", (key,)).fetchone())
        if url.path.startswith("/api/notes/") and self.command in ("PUT", "DELETE"):
            key = url.path[len("/api/notes/"):]
            if not key.isdecimal() or len(key) > 18:
                raise Problem(404, "无效的笔记编号")
            item = self.payload()
            rev = item.get("revision") if isinstance(item, dict) else None
            if type(rev) is not int or not 0 < rev <= 2**63 - 1:
                raise Problem(400, "缺少有效的笔记版本")
            if self.command == "PUT":
                result = db.execute("""UPDATE notes SET title=?,body=?,tags=?,updated=?,revision=revision+1
                    WHERE id=? AND revision=?""", (*values(item), key, rev))
            else:
                result = db.execute("DELETE FROM notes WHERE id=? AND revision=?", (key, rev))
            current = db.execute("SELECT * FROM notes WHERE id=?", (key,)).fetchone()
            if result.rowcount:
                return 200, read(current) if current else {"deleted": True}
            if current:
                raise Problem(409, "笔记已在另一窗口更改。请保留副本，再刷新页面。")
        raise Problem(404, "页面或笔记不存在")

    def handle_request(self):
        try:
            host = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != host or self.headers.get("Origin", "http://" + host) != "http://" + host:
                raise Problem(403, "访问来源无效")
            if self.command != "GET" and (
                self.headers.get("X-Notebook") != "1" or self.headers.get_content_type() != "application/json"
            ):
                raise Problem(403, "仅接受本地应用的 JSON 请求")
            if self.command == "GET" and urlsplit(self.path).path in PAGES:
                name, mime = PAGES[urlsplit(self.path).path]
                self.send_bytes(200, (HERE / name).read_bytes(), mime)
                return
            with closing(sqlite3.connect(self.server.database, timeout=4)) as db, db:
                db.row_factory = sqlite3.Row
                status, data = self.route(db)
                if self.command in ("POST", "PUT"):
                    snapshot = backup(db)
                    if (len(snapshot["notes"]) > 500
                            or len(json.dumps(snapshot, ensure_ascii=False).encode("utf-8")) > MAX_BYTES):
                        raise Problem(413, "示例容量上限为 500 篇且备份不能超过 4 MiB")
            self.reply(status, data)
        except Problem as error:
            self.reply(error.status, {"error": str(error)})
        except (ValueError, UnicodeError, RecursionError):
            self.reply(400, {"error": "内容格式无效，请检查输入。"})
        except sqlite3.Error:
            self.reply(503, {"error": "本地数据库暂时不可用。请检查磁盘后重试。"})

    do_GET = do_POST = do_PUT = do_DELETE = handle_request


PAGES = {"/": ("index.html", "text/html"), "/notes.css": ("notes.css", "text/css"),
         "/notes.js": ("notes.js", "application/javascript"), "/lake.svg": ("lake.svg", "image/svg+xml"),
         "/logo.svg": ("logo.svg", "image/svg+xml")}


def make_server(database, port=8765, demo=True):
    with closing(sqlite3.connect(database)) as db, db:
        if not db.execute("SELECT name FROM sqlite_master WHERE name='notes'").fetchone():
            db.execute("BEGIN IMMEDIATE")
            db.execute(DDL)
            if demo:
                for item in DEMO:
                    insert(db, item)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.database = database
    return server


DEMO = [
    {"title":"书店里的一小时","tags":["阅读"],"body":"沿着文学区的书脊看过去，找到一本关于本地植物的小册子。\n\n下次去江边，带上它再出发。"},
    {"title":"给阳台留点绿","tags":["生活","清单"],"body":"薄荷换了透气的陶盆。浇水前摸摸表土，等干透再浇。\n\n周末要做\n· 修剪迷迭香\n· 留一些罗勒种子\n· 洗干净小喷壶"},
    {"title":"晴天的骑行路线","tags":["出行"],"body":"从市集出发，沿旧铁轨骑行，穿过公园后右转到码头。过午少有树荫，最好提早出发。"},
    {"title":"春天的颜色","tags":["灵感","生活"],"body":"收集自然里微妙的绿色，给下个月的画稿做参考。\n\n雨后的竹叶，刚剥开的青豆，浅水里晃动的树影。"},
    {"title":"周末出行清单","tags":["清单","出行"],"body":"背上一只轻便的帆布包，沿江堤走一段。\n\n带上这些\n· 水壶和一点干粮\n· 折叠坐垫\n· 纸质地图\n· 速写本和铅笔"},
    {"title":"湖畔的清晨","tags":["随笔","灵感"],"body":"天刚亮，山的轮廓还浸在雾里。\n\n我顺着石阶走到水边。昨夜的雨落在芦苇叶上，几颗水珠贴着叶尖，轻轻一晃，便掉进了湖里。\n\n远处的小船划开一条细线。太阳爬过山脊时，水面才慢慢有了颜色。\n\n下次再来，记得带上速写本，把那两只白鹭画下来。"},
]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="澄笺，本地笔记")
    cli.add_argument("--db", type=Path, default=HERE / "local-data" / "notes.sqlite3")
    cli.add_argument("--port", type=int, default=8765)
    cli.add_argument("--empty", action="store_true", help="新库不添加示例笔记")
    options = cli.parse_args()
    if not 0 <= options.port <= 65535:
        cli.error("端口范围 0 到 65535")
    try:
        options.db.parent.mkdir(parents=True, exist_ok=True)
        with make_server(options.db, options.port, not options.empty) as service:
            print(f"http://127.0.0.1:{service.server_port}/", flush=True)
            service.serve_forever()
    except KeyboardInterrupt:
        pass
    except (sqlite3.Error, OSError) as error:
        cli.error(f"启动失败，请检查数据库路径和端口。{error}")
