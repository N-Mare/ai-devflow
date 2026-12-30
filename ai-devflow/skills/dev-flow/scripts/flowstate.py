"""Task scheduling, evidence and conservative recovery with a single state writer."""
import json
import os
from pathlib import Path
import re
import subprocess
import shutil
from graphlib import TopologicalSorter, CycleError
from foundation import (require, now, stamp, atomic, load, lock, data_bytes, digest,
                        inside, relpath, linked, short, file_hash)

DB="docs/plans/state/tasks.json"
ASSETS=Path(__file__).resolve().parents[1]/"assets"/"templates"
LEVELS=("lite","standard","professional","enterprise")
ACTIVE=("in-progress","review","testing")
HOLD=("paused","waiting-approval","blocked","failed")
TRANSITIONS={
    "backlog":{"planned","cancelled"},
    "planned":{"ready","cancelled"},
    "ready":{"in-progress","cancelled",*HOLD},
    "in-progress":{"review","cancelled",*HOLD},
    "review":{"testing","in-progress","reopened",*HOLD},
    "testing":{"done","reopened","in-progress",*HOLD},
    "done":{"reopened"},"cancelled":{"reopened"},
    "reopened":{"ready","cancelled"},
    **{s:{"ready","cancelled","reopened"} for s in HOLD}
}
STAGES=("initializing","discovering","requirements","designing","architecting","planning",
        "implementing","reviewing","testing","acceptance","releasing","operating",
        "waiting-approval","blocked","paused","recovering","failed","completed","cancelled")

def overlaps(lhs,rhs):
    for a in lhs:
        for b in rhs:
            x,y=a.casefold()+"/",b.casefold()+"/"
            if x.startswith(y) or y.startswith(x):
                return True
    return False

def validate(data):
    require(data["format"]==1 and data["level"] in LEVELS and data["stage"] in STAGES,"状态文件版本、等级或阶段不兼容")
    require(isinstance(data["revision"],int) and data["revision"]>=0,"revision 无效")
    short(data["name"])
    tasks=data["tasks"]
    require(isinstance(tasks,list),"tasks 必须是数组")
    ids={}
    for t in tasks:
        key=t["id"]
        require(re.fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,49}",key) and key not in ids,"任务编号非法或重复")
        ids[key]=t
        for field in ("title","accept","requirement"):
            short(t[field])
        require(isinstance(t["scope"],list) and t["scope"] and all(s==relpath(s) for s in t["scope"]),"scope 必须是有效相对路径列表")
        require(isinstance(t["after"],list) and len(t["after"])==len(set(t["after"])),"after 无效")
        require(t["status"] in TRANSITIONS and t["priority"] in ("P0","P1","P2","P3"),"未知状态或优先级")
        if t["status"] in ACTIVE:
            short(t["agent"])
        if t["status"] in ("testing","done"):
            require(t.get("review_result") in ("PASS","PASS_WITH_NOTES"),"未记录审查通过 "+key)
            short(t.get("note"))
        if t["status"]=="done":
            require(t.get("test_result")=="PASS","未记录验收通过 "+key)
            require(t.get("evidence") and t.get("evidence_hash"),"完成证据不全")
            relpath(t["evidence"])
    for k,t in ids.items():
        require(all(dep in ids for dep in t["after"]),k+" 的依赖不存在")
    try:
        tuple(TopologicalSorter({k:t["after"] for k,t in ids.items()}).static_order())
    except CycleError as exc:
        raise ValueError("循环依赖 "+" → ".join(exc.args[1]))
    busy=[]
    for t in tasks:
        if t["status"] in ACTIVE+("done",):
            require(all(ids[k]["status"]=="done" for k in t["after"]),"前置任务未完成 "+t["id"])
        if t["status"] in ACTIVE:
            require(not any(overlaps(t["scope"],b["scope"]) for b in busy),"存在多个写入者")
            busy.append(t)
    return ids

def check_evidence(root,ids):
    for t in ids.values():
        if t["status"]=="done":
            p=inside(root,t["evidence"])
            require(p.is_file() and file_hash(p)==t["evidence_hash"],"完成证据丢失或变化，请复验 "+t["id"])

def preflight(root):
    if not shutil.which("git"):
        return {"repository":False,"available":False}
    def git(*parts):
        env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_TERMINAL_PROMPT":"0","GIT_OPTIONAL_LOCKS":"0"})
        p=subprocess.run(["git","--no-optional-locks","-c","core.fsmonitor=false","-c","core.hooksPath=",
                          "-c","core.untrackedCache=false","-C",str(root),*parts],
                         env=env,capture_output=True,timeout=18)
        return p.returncode,p.stdout.decode("utf-8","replace").rstrip("\r\n")
    code,top=git("rev-parse","--show-toplevel")
    if code:
        require(not any((d/".git").exists() for d in (root,*root.parents)),"仓库不可读，请人工核查")
        return {"repository":False,"available":True}
    c,branch=git("symbolic-ref","--short","-q","HEAD")
    hc,head=git("rev-parse","--verify","HEAD")
    code,stat=git("status","--porcelain=v1","-z","--untracked-files=normal","--ignore-submodules=all","--",".")
    require(code==0,"Git 状态读取失败")
    ic,index=git("ls-files","--stage","-z","--",".")
    require(ic==0,"Git 暂存索引读取失败")
    return {"repository":True,"at_top":Path(top).resolve()==root,"branch":branch or "(detached)",
            "index_hash":digest(index.encode()),"nested_worktrees":"子模块内部修改需另行检查",
            "head":head if not hc else None,"dirty":bool(stat),"status_hash":digest(stat.encode()),
            "staged":any(row and row[0] not in " ?!" for row in stat.split("\0")),
            "note":"仅报告工作目录范围。提交前逐项核实暂存差异与用户修改。"}

def snapshot(root):
    result={}
    skip={".git",".hg",".svn","__pycache__","node_modules",".venv","venv",".cache",".pytest_cache",
          "dist","build","coverage",".work",".devflow-managed","target","out",".tox",".mypy_cache"}
    excluded=(".log",".zip",".7z",".exe",".dll",".db",".db-wal",".db-shm",".sqlite",".sqlite3",".dat",".pfx",
              ".key",".pem",".pyc",".p12",".token",".bak",".tar",".gz",".bin",".kdbx",".jks")
    omitted=0
    def problem(err):
        raise err
    for parent,dirs,files in os.walk(root,onerror=problem):
        folder=Path(parent)
        dirs[:]=[d for d in dirs if d.lower() not in skip and not linked(folder/d)]
        if folder==root/".ai":
            dirs[:]=[d for d in dirs if d.lower() not in ("state","history","cache")]
        for name in files:
            if folder==root/".ai" and name.lower() in ("progress.md","handoff.md"): continue
            f=folder/name
            rel=f.relative_to(root).as_posix()
            if rel==DB or rel=="docs/plans/state/execution.jsonl":
                continue
            if (name.lower().startswith((".env",".netrc","id_rsa","id_ed25519","secret","credentials"))
                or name.lower().endswith(excluded) or linked(f) or not f.is_file() or f.stat().st_size>10*1024**2):
                omitted+=1
                continue
            result[rel]=file_hash(f)
    return result,omitted

def ready(data,ids,slots):
    require(1<=slots<=3,"子 Agent 并发上限为 3")
    if data["stage"] in ("paused","failed","cancelled","completed","waiting-approval","blocked"):
        return {"selected":[],"reason":"项目暂停或已结束"}
    busy=[i["scope"] for i in ids.values() if i["status"] in ACTIVE]
    selected=[]
    waits={}
    for t in sorted(ids.values(),key=lambda t:(t["priority"],t["id"])):
        if t["status"]!="ready": continue
        reason=""
        if any(ids[d]["status"]!="done" for d in t["after"]): reason="前置任务未完成"
        elif any(overlaps(s,t["scope"]) for s in busy): reason="写入范围重叠"
        elif len(busy)>=slots: reason="等待并发位置"
        if reason: waits[t["id"]]=reason
        else:
            busy.append(t["scope"])
            selected.append(t["id"])
    return {"selected":selected,"deferred":waits}

def owned(root,name,marker):
    p=inside(root,name)
    require(not p.exists() or p.read_bytes().startswith(marker.encode()),"保留已有文件，需核对 "+name)
    return p

def progress(root,d):
    first="<!-- devflow:progress-v1 -->"
    p=owned(root,".ai/PROGRESS.md",first)
    n=len(d["tasks"])
    done=sum(t["status"]=="done" for t in d["tasks"])
    pct="%d%%"%(100*done/n) if n else "尚无任务"
    lines=[first,"# "+d["name"],"",f"项目阶段 {d['stage']} · 修订 {d['revision']} · 按任务数完成 {done}/{n}（{pct}）",
           "","由任务状态生成。工作量、用户验收与发布审批另行核实。",""]
    dispatch=ready(d,validate(d),3)
    for t in d["tasks"]:
        waiting=dispatch.get("deferred",{}).get(t["id"])
        status=t["status"]
        if status=="ready":
            status=waiting or dispatch.get("reason") or "可领取"
        if t["after"]: status+=" · 前置 "+", ".join(t["after"])
        lines.append("- [{}] {} · {} · {} · {} ".format("x" if t["status"]=="done" else " ",t["id"],t["priority"],t["title"],status))
    atomic(p,"\n".join(lines)+"\n")
    return {"revision":d["revision"],"done":done,"total":n,"ratio":pct}

def persist(root,d,event,key=""):
    validate(d)
    owned(root,".ai/PROGRESS.md","<!-- devflow:progress-v1 -->")
    log=inside(root,"docs/plans/state/execution.jsonl")
    require(not log.exists() or log.is_file(),"执行日志不可用")
    d.update(revision=d["revision"]+1,updated=now())
    atomic(inside(root,DB),data_bytes(d))
    rec={"time":d["updated"],"revision":d["revision"],"event":event,"task":key}
    rec["stage"]=d["stage"]
    if key:
        task=next(t for t in d["tasks"] if t["id"]==key)
        rec.update({k:task[k] for k in ("status","agent","review_result","test_result","evidence","evidence_hash") if k in task})
    with log.open("a",encoding="utf-8") as f:
        f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    return progress(root,d)

def init(root,args,db):
    if db.exists():
        data=load(db)
        validate(data)
        return {"result":"EXISTING","level":data["level"],"revision":data["revision"]}
    d={"format":1,"name":short(args.name or root.name),"level":args.level,"revision":0,"stage":"planning","tasks":[]}
    files={"AGENTS.md":"project/AGENTS.md",".ai/CONTEXT.md":"memory/CONTEXT.md",".ai/.gitignore":"memory/gitignore",
           ".ai/MEMORY.md":"memory/MEMORY.md"}
    if args.level!="lite":
        files.update({"docs/requirements/prd.md":"requirements/prd.md","docs/plans/roadmap.md":"planning/roadmap.md",
                      "docs/testing/acceptance.md":"testing/acceptance.md"})
    if args.level in ("professional","enterprise"):
        files.update({"docs/architecture/overview.md":"architecture/overview.md","docs/deployment/release.md":"deployment/release.md",
                      "docs/design/flows.md":"design/flows.md","docs/security/risk.md":"security/risk.md"})
    owned(root,".ai/PROGRESS.md","<!-- devflow:progress-v1 -->")
    require(not inside(root,"docs/plans/state/execution.jsonl").exists(),"已有独立执行记录，请先核实")
    written,skipped=[],[]
    for dest,src in files.items():
        target=inside(root,dest)
        if target.exists() or (dest=="AGENTS.md" and inside(root,"AGENTS.override.md").exists()):
            skipped.append(dest)
            continue
        atomic(target,(ASSETS/src).read_text(encoding="utf-8").replace("{{PROJECT}}",d["name"]),new=True)
        written.append(dest)
    persist(root,d,"init")
    written.extend([DB,"docs/plans/state/execution.jsonl",".ai/PROGRESS.md"])
    return {"result":"NEW","created":written,"preserved":skipped,"level":d["level"]}

def checkpoint(root,d,db,args):
    fp,omitted=snapshot(root)
    content={"at":now(),"revision":d["revision"],"db_hash":file_hash(db),"db":d,"git":preflight(root),
             "files":fp,"omitted_large_or_private":omitted,"next":short(args.next)}
    name=".ai/state/checkpoints/"+stamp()+".json"
    hand=owned(root,".ai/HANDOFF.md","<!-- devflow:handoff-v1 -->")
    dest=owned(root,".ai/state/session.json",'{\n  "devflow_session": 1,')
    raw=data_bytes(content)
    atomic(inside(root,name),raw,new=True)
    atomic(dest,data_bytes({"devflow_session":1,"checkpoint":name,"sha256":digest(raw)}))
    atomic(hand,"<!-- devflow:handoff-v1 -->\n# "+d["name"]+" · 交接\n\n下一步 "+content["next"]+
           "\n\n先运行 resume-check，核对工作区与审批。旧的单次授权不可复用。\n\n记录 "+name+"\n")
    return {"checkpoint":name,"files":len(fp),"omitted":omitted,"revision":d["revision"]}

def resume(root,db):
    meta=load(inside(root,".ai/state/session.json"))
    name=meta["checkpoint"]
    require(re.fullmatch(r"\.ai/state/checkpoints/[0-9TZ]+\.json",name),"检查点位置无效")
    p=inside(root,name)
    require(file_hash(p)==meta["sha256"],"检查点校验失败")
    c=load(p)
    fp,omit=snapshot(root)
    changed=sorted(f for f in set(c["files"])|set(fp) if c["files"].get(f)!=fp.get(f))
    git=preflight(root)
    flags=[]
    if not db.is_file() or file_hash(db)!=c["db_hash"]: flags.append("state")
    try:
        check_evidence(root,validate(c["db"]))
    except (ValueError,OSError):
        flags.append("evidence")
    if changed: flags.append("working-files")
    if c["git"]!=git: flags.append("git")
    return {"result":"DRIFT" if flags else "MATCH","flags":flags,"changed":changed[:40],
            "changed_count":len(changed),"omitted":omit,"checkpoint":name,"next_for_review":c["next"],
            "pending":[t["id"] for t in c["db"]["tasks"] if t["status"] not in ("done","cancelled")],
            "warning":"仅比较纳入快照的内容。需核对被排除的资源、用户修改与授权；未执行恢复写入。"}

def run(root,a):
    cmd=a.cmd
    db=inside(root,DB)
    if cmd=="init":
        with lock(root,".ai/state/writer.lock"): return init(root,a,db)
    if cmd=="resume-check": return resume(root,db)
    if cmd in ("status","validate-tasks","ready"):
        d=load(db)
        ids=validate(d)
        check_evidence(root,ids)
        if cmd=="status": return dict(d,dispatch=ready(d,ids,3))
        if cmd=="ready": return ready(d,ids,a.slots)
        return {"result":"VALID","tasks":len(ids),"revision":d["revision"]}
    require(db.is_file(),"尚未初始化")
    with lock(root,".ai/state/writer.lock"):
        d=load(db)
        ids=validate(d)
        key=getattr(a,"id","")
        if cmd in ("checkpoint","progress"): check_evidence(root,ids)
        if cmd=="checkpoint": return checkpoint(root,d,db,a)
        if cmd=="progress": return progress(root,d)
        if cmd in ("add","move"):
            require(d["stage"] not in ("paused","cancelled","blocked","failed","completed","waiting-approval"),
                    "项目处于暂停或结束状态，核定范围后再切换阶段")
        if cmd=="add":
            d["tasks"].append({"id":key,"title":short(a.title),"priority":a.priority,
                "after":a.after,"scope":[relpath(x) for x in a.scope],"accept":short(a.accept),
                "requirement":short(a.requirement),"status":"ready","agent":None})
        elif cmd=="stage":
            if a.stage=="completed":
                require(ids and all(t["status"] in ("cancelled","done") for t in ids.values()),"还有未完成任务")
                check_evidence(root,ids)
            d["stage"]=a.stage
        elif cmd=="move":
            t=ids[key]
            require(a.state in TRANSITIONS[t["status"]],"状态转换无效")
            if a.state=="in-progress":
                require(d["stage"] not in ("paused","cancelled","blocked","failed","completed","waiting-approval"),"项目暂停")
                require(sum(i["status"] in ACTIVE for i in ids.values() if i is not t)<3,"并发已满")
                check_evidence(root,ids)
                t["agent"]=short(a.agent)
            if a.state in (*HOLD,"cancelled","reopened","testing"): t["note"]=short(a.note)
            if a.state=="testing":
                require(a.review_result in ("PASS","PASS_WITH_NOTES"),"审查未明确通过，请返回开发或标记阻塞")
                t["review_result"]=a.review_result
            else:
                require(a.review_result is None,"仅进入 testing 时提交通过结论，失败时请用 --note 记录问题")
            if a.state=="done":
                require(a.test_result=="PASS","请先核实验收通过，失败时返回开发或标记阻塞")
                check_evidence(root,ids)
                t["test_result"]=a.test_result
                require(a.evidence,"缺少验收证据")
                evidence=relpath(a.evidence).casefold()
                require(not evidence.startswith((".ai/","docs/plans/state/",".git/",".devflow-managed/"))
                        and not evidence.endswith((".lock",".tmp")),"请提交独立且不会自动重写的验收报告")
                path=inside(root,a.evidence)
                require(path.is_file() and path.stat().st_size>0,"证据为空或不存在")
                t.update(evidence=relpath(a.evidence),evidence_hash=file_hash(path))
            else:
                require(a.test_result is None,"仅进入 done 时记录验收通过，失败时请用 --note 记录问题")
            if a.state not in ("testing","done"):
                t.pop("review_result",None)
                t.pop("test_result",None)
            if a.state=="reopened":
                t.pop("evidence",None)
                t.pop("evidence_hash",None)
            t["status"]=a.state
            t["updated"]=now()
        else: raise ValueError("未知命令")
        return persist(root,d,cmd,key)
