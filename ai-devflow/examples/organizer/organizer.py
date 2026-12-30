"""Reversible file organizer for four generated demo files, never an arbitrary folder."""
import argparse
from pathlib import Path
import stat
import sys

ROOT = Path.cwd() / "devflow-demo-files"
FILES = {
    "札记.md": "# 山路\n午后抵达溪畔。\n",
    "书单.txt": "月亮与六便士\n瓦尔登湖\n",
    "清单.csv": "物品,数量\n水杯,1\n铅笔,2\n",
    "采集.log": "demo,ok\n",
}
CATEGORIES = {".md": "文稿", ".txt": "文稿", ".csv": "表格", ".log": "记录"}
MARK = ROOT / ".devflow-fixture"
SIGN = b"devflow.organizer.demo.v1\n"


def seed():
    ROOT.mkdir()
    with MARK.open("xb") as stream:
        stream.write(SIGN)
    for filename, text in FILES.items():
        with (ROOT / filename).open("xb") as stream:
            stream.write(text.encode("utf-8"))
    print("已生成 4 个演示文件", ROOT)


def exists(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
            or (not directory and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1))
            or (directory and not stat.S_ISDIR(info.st_mode))):
        raise ValueError(f"不支持的路径类型或链接 {path.name}")
    return True


def require_data(path, expected):
    if not exists(path) or path.stat().st_size != len(expected) or path.read_bytes() != expected:
        raise ValueError(f"{path.name} 缺失或有变动，已停止")


def plan(reverse=False):
    if not exists(ROOT, directory=True):
        raise ValueError("请先在空白测试目录中运行 seed")
    require_data(MARK, SIGN)
    steps = []
    for filename, text in FILES.items():
        source = ROOT / filename
        target = ROOT / CATEGORIES[source.suffix] / filename
        exists(target.parent, directory=True)
        if reverse:
            source, target = target, source
        data = text.encode("utf-8")
        if exists(target):
            if exists(source):
                raise ValueError(f"{target.name} 同时存在于两处，不会覆盖")
            require_data(target, data)
            continue  # This step was already completed.
        require_data(source, data)
        steps.append((source, target, data))
    return steps


def main():
    cli = argparse.ArgumentParser(description="只整理当前目录下由本程序生成的演示文件")
    cli.add_argument("action", choices=["seed", "preview", "apply", "undo"])
    cli.add_argument("--confirm", action="store_true", help="确认移动演示文件")
    args = cli.parse_args()
    if args.action in {"apply", "undo"} and not args.confirm:
        cli.error("移动前需传入 --confirm")
    try:
        if args.action == "seed":
            seed()
            return 0
        preview = args.action == "preview"
        steps = plan(reverse=args.action == "undo")
        for source, target, data in steps:
            print(source.relative_to(ROOT).as_posix(), "->", target.relative_to(ROOT).as_posix())
            if not preview:
                target.parent.mkdir(exist_ok=True)
                exists(target.parent, directory=True)
                require_data(source, data)
                with target.open("xb") as stream:
                    stream.write(data)
                require_data(target, data)
                require_data(source, data)
                source.unlink()
        print("预计移动" if preview else "已移动", len(steps), "个演示文件")
    except (OSError, ValueError) as error:
        print("未完成操作，请检查演示目录。", error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
