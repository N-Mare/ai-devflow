"""Conservative local file primitives for the DevFlow toolkit (Python 3.9+)."""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import stat
import tempfile

def require(truth, message):
    if not truth:
        raise ValueError(message)

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

def data_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode("utf-8")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def file_hash(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(262144),b""):
            h.update(block)
    return h.hexdigest()

def linked(path):
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(),"st_file_attributes",0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except FileNotFoundError:
        return False

def relpath(name):
    s=str(name).replace("\\","/")
    require(s and not s.startswith("/") and not PureWindowsPath(s).drive and ":" not in s,"必须使用项目相对路径")
    for p in s.split("/"):
        require(p not in ("",".","..") and p==p.rstrip(" .") and not PureWindowsPath(p).is_reserved()
                and not any(ord(ch)<32 or ch in '<>"|?*' for ch in p),"路径无效或存在越界风险")
    return s

def inside(root,name):
    path=root
    for part in relpath(name).split("/"):
        path=path/part
        require(not linked(path),"拒绝进入链接或重解析点 "+str(path.name))
    require(root in path.resolve().parents,"超出选定目录")
    return path

def atomic(path,data,*,new=False):
    require(not linked(path),"目标是链接")
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=data if isinstance(data,bytes) else data.encode("utf-8")
    fd,tmp=tempfile.mkstemp(prefix=".devflow-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        if not new: os.replace(tmp,path)
        elif os.name=="nt": os.rename(tmp,path)
        else: os.link(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)

@contextmanager
def lock(root,relative):
    p=inside(root,relative)
    try:
        atomic(p,str(os.getpid()),new=True)
    except FileExistsError:
        raise ValueError("已有操作占用锁；中断后请先核对进程及数据："+relative)
    try:
        yield
    finally:
        p.unlink(missing_ok=True)

def load(path):
    require(path.is_file(),"缺少文件 "+path.name)
    return json.loads(path.read_text(encoding="utf-8-sig"))

def short(value,limit=300):
    require(isinstance(value,str) and 0<len(value.strip())<=limit and value.isprintable(),"请使用不超过 %s 字的单行文字"%limit)
    return value.strip()
