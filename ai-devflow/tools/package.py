"""Build and verify a portable, reproducible DevFlow archive using the standard library."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "tools/release-files.txt"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read_files():
    names = (ROOT / MANIFEST).read_text(encoding="utf-8").splitlines()
    require(names == sorted(set(names)) and MANIFEST in names, "交付清单重复或顺序错误")
    files = {}
    for name in names:
        rel = PurePosixPath(name)
        require(name == rel.as_posix() and not rel.is_absolute() and ".." not in rel.parts
                and not any(c in name for c in ":\\") and ".git" not in rel.parts
                and "local-data" not in rel.parts and not rel.name.startswith(".env"), name)
        path = ROOT
        for part in rel.parts:
            path /= part
            require(not path.is_symlink() and not getattr(path.lstat(), "st_file_attributes", 0)
                    & stat.FILE_ATTRIBUTE_REPARSE_POINT, "拒绝打包链接 " + name)
        require(path.is_file() and ROOT in path.resolve().parents, name)
        files[name] = path.read_bytes()
    return files


def validate(files):
    links = 0
    for name, raw in files.items():
        text = raw.decode("utf-8-sig")
        if name.endswith((".md", ".html", ".txt", ".json")):
            require(not re.search(r"[a-zA-Z]:[\\/]Users[\\/]\d+", text), "文档含本机路径 " + name)
        if not name.endswith(".md"):
            continue
        for ref in re.findall(r"\[[^\]\n]+\]\(([^)]+)\)", text):
            if ref.startswith(("http://", "https://")):
                continue
            target, _, anchor = ref.partition("#")
            path = (ROOT / name).parent / target if target else ROOT / name
            rel = path.resolve().relative_to(ROOT).as_posix()
            require(rel in files or any(n.startswith(rel + "/") for n in files), name + " -> " + ref)
            if anchor:
                require(('id="' + anchor + '"').encode() in files[rel], "链接锚点不存在 " + ref)
            links += 1

    page = files["START.html"].decode()
    match = re.search(r'<script type="application/json" id="dataset">(.*?)</script>', page, re.S)
    require(match, "手册数据不存在")
    rows = json.loads(match[1])["rows"]
    for key, count in dict(prompts=25, decisions=223, sop=18, flows=8, learn=6, files=8).items():
        require(len(rows[key]) == count, "手册缺项 " + key)
    for entry in rows["decisions"]:
        require(entry["id"] + " | " + entry["choice"] + " | " + entry["title"] + " |" in
                files["docs/decisions-matrix.md"].decode(), "手册与决策矩阵不一致 " + entry["id"])

    preview = json.loads(files["reports/install-files.json"])
    require(preview["result"] == "PREVIEW" and not preview["conflicts"] and not preview["config_edits"],
            "全局预览有冲突或待核查变更")
    payload = {(".agents/" if name.startswith("skills/") else ".codex/") + name:
               hashlib.sha256(raw).hexdigest() for name, raw in files.items() if name.startswith(("skills/", "agents/"))}
    require(payload == {item["file"]: item["after"] for item in preview["changes"]}, "预览与交付内容不符")
    validation = json.loads(subprocess.check_output([sys.executable, "-B", str(ROOT / "devflow.py"), "validate-skills"]))
    require(validation["payload_files"] == len(payload), "发现交付清单之外的技能文件")
    print(f"{len(files)} files, {links} Markdown references, {len(payload)} installation entries")


def main():
    files = read_files()
    validate(files)
    version = files["VERSION"].decode().strip()
    require(re.fullmatch(r"\d+\.\d+\.\d+(-[a-z0-9.]+)?", version), "版本格式错误")
    result = ROOT.parent / f"AI-DevFlow-v{version}.zip"
    digest_file = result.with_suffix(".zip.sha256")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, content in files.items():
            item = zipfile.ZipInfo("ai-devflow/" + name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(buf) as archive:
        require(archive.testzip() is None, "ZIP 完整性校验失败")
        for name, content in files.items():
            require(archive.read("ai-devflow/" + name) == content, name)
    raw = buf.getvalue()
    digest = hashlib.sha256(raw).hexdigest()
    check = (digest + "  " + result.name + "\n").encode("utf-8")
    items = [(result, raw), (digest_file, check)]
    for path, data in items:
        require(not path.is_symlink() and (not path.exists() or path.read_bytes() == data),
                "已有不同文件，请先核实版本和文件内容 " + path.name)
    for path, data in items:
        if not path.exists():
            with path.open("xb") as output:
                output.write(data)
    print(result, len(raw), digest)


if __name__ == "__main__":
    main()
