"""Offline installation of named DevFlow skills and roles only. No AGENTS.md or config edits."""
import os
from pathlib import Path
import re
from foundation import require, digest, data_bytes, load, stamp, inside, linked, relpath, atomic, lock, file_hash

ROOT=Path(__file__).resolve().parents[3]
SKILLS=("dev-flow","dev-init","dev-requirements","dev-architecture","dev-plan","dev-implement",
        "dev-review","dev-qa","dev-git","dev-release","dev-maintain","dev-context","dev-status")
ROLES=("product-manager","architect","designer","developer","reviewer","qa-engineer","devops")

def safe_name(name):
    parts=relpath(name).split("/")
    role=len(parts)==3 and parts[:2]==[".codex","agents"] and parts[-1] in {n+".toml" for n in ROLES}
    skill=len(parts)>=4 and parts[:2]==[".agents","skills"] and parts[2] in SKILLS
    require((role or skill) and "/".join(parts)==name,"非法托管目标 "+name)
    return name

def payload():
    require((ROOT/"VERSION").is_file() and (ROOT/"agents").is_dir(),"请从完整工具包根目录使用 devflow.py 管理安装")
    out={}
    for name in SKILLS:
        folder=inside(ROOT,"skills/"+name)
        index=inside(folder,"SKILL.md")
        text=index.read_text(encoding="utf-8")
        require(text.startswith("---\n") and "\nname: "+name+"\n" in text and "\ndescription:" in text,"技能入口损坏 "+name)
        for f in sorted(folder.rglob("*")):
            require(not linked(f),"工具包不接受链接")
            if not f.is_file() or "__pycache__" in f.parts or f.suffix==".pyc":continue
            rel=f.relative_to(folder).as_posix()
            require(f.suffix in (".md",".yaml",".py",".json",".txt") or f.name=="gitignore","未预期的技能资源 "+rel)
            out[safe_name(".agents/skills/"+name+"/"+rel)]=f.read_bytes()
    for role in ROLES:
        src=inside(ROOT,"agents/"+role+".toml")
        s=src.read_text(encoding="utf-8")
        require(all(re.search("(?m)^"+k+r"\s*=",s) for k in ("name","description","developer_instructions")),"角色字段不全 "+role)
        out[safe_name(".codex/agents/"+role+".toml")]=src.read_bytes()
    return out

def manifest(version,files):
    return {"product":"AI DevFlow","version":version,"files":{name:digest(b) for name,b in sorted(files.items())}}

def read_manifest(p):
    if not p.exists():return manifest("",{})
    m=load(p)
    require(m["product"]=="AI DevFlow" and isinstance(m["files"],dict),"非 DevFlow 清单")
    for name,h in m["files"].items():
        safe_name(name)
        require(re.fullmatch("[a-f0-9]{64}",h),"文件摘要错误")
    return m

def retrieve(root,base,m,backup=False):
    result={}
    conflicts=[]
    for k,h in m["files"].items():
        p=inside(root,base+safe_name(k))
        if not p.is_file() or file_hash(p)!=h:
            conflicts.append(k)
        elif backup:
            result[k]=p.read_bytes()
    return result,conflicts

def inspect(root,base,operation,source,version,snapshot):
    if operation=="recover":return recovery_plan(root,base)
    require(not inside(root,base+"/pending.json").exists(),"上次操作中断。先检查 preview --operation recover")
    state=inside(root,base+"/manifest.json")
    old=read_manifest(state)
    previous,issues=retrieve(root,"",old,True)
    desired=manifest(version,source)
    if operation=="verify":
        if not old["files"]:
            issues.append("未安装")
        for k in sorted(set(desired["files"])|set(old["files"])):
            if desired["files"].get(k)!=old["files"].get(k) and k not in issues:
                issues.append(k)
        if old["version"]!=version:issues.append("版本不一致")
        return {"result":"MISMATCH" if issues else "VERIFIED","issues":issues,"managed":len(old["files"])},None
    if operation=="rollback":
        require(re.fullmatch("[0-9TZ]+",snapshot),"请指定有效的 --snapshot 快照编号")
        prefix=base+"/snapshots/"+snapshot+"/"
        p=inside(root,prefix+"manifest.json")
        require(p.is_file(),"备份快照不存在")
        desired=read_manifest(p)
        source,missing=retrieve(root,prefix+"files/",desired,True)
        require(not missing,"快照丢失或被更改")
    if operation in ("update","uninstall","backup"):require(old["files"],"未安装本工具包")
    if operation=="install" and old["files"] and old!=desired:
        raise ValueError("已有受管安装，请审查 update 预览")
    if operation=="uninstall":
        desired=manifest("",{})
        source={}
    if operation=="backup":
        desired,source=old,previous
    changes=[]
    for k in sorted(set(desired["files"])|set(old["files"])):
        oldhash=old["files"].get(k)
        newhash=desired["files"].get(k)
        p=inside(root,k)
        if oldhash is None and p.exists(): issues.append(k)
        if oldhash!=newhash:
            mode="add" if oldhash is None else ("remove" if newhash is None else "replace")
            changes.append({"operation":mode,"file":k,"before":oldhash,"after":newhash})
    # Do not merge an existing unowned skill directory, even if filenames differ.
    for n in SKILLS:
        folder=".agents/skills/"+n
        if any(k.startswith(folder+"/") for k in desired["files"]) and not any(k.startswith(folder+"/") for k in old["files"]):
            path=inside(root,folder)
            if path.exists() and (not path.is_dir() or any(linked(e) or not e.is_dir() for e in path.rglob("*"))):
                issues.append(folder)
    record={"operation":operation,"from":old["version"],"to":desired["version"],
            "managed_before":len(old["files"]),"changes":changes,"conflicts":sorted(set(issues)),
            "config_edits":[],"result":"CONFLICT" if issues else "PREVIEW"}
    token={"root":str(root),"base":base,"snapshot":snapshot,"action":operation,
           "before":old,"after":desired,"state_sha":file_hash(state) if state.exists() else None}
    if not issues:record["fingerprint"]=digest(data_bytes(token))
    return record,(old,previous,desired,source)

def recovery_plan(root,base):
    pending=inside(root,base+"/pending.json")
    journal=load(pending)
    sid=journal["snapshot"]
    require(re.fullmatch("[0-9TZ]+",sid),"中断日志损坏")
    prefix=base+"/snapshots/"+sid+"/"
    mpath=inside(root,prefix+"manifest.json")
    require(mpath.is_file() and file_hash(mpath)==journal["before"],"原始快照损坏")
    old=read_manifest(mpath)
    new=journal["after"]
    before,issues=retrieve(root,prefix+"files/",old,True)
    state=inside(root,base+"/manifest.json")
    require(read_manifest(state) in (old,new),"工具包清单已被外部修改")
    changes=[]
    for k in sorted(set(old["files"])|set(new["files"])):
        p=inside(root,safe_name(k))
        have=file_hash(p) if p.is_file() else None
        want=old["files"].get(k)
        if (p.exists() and not p.is_file()) or have not in (want,new["files"].get(k)):
            issues.append(k)
        elif have!=want:
            changes.append({"file":k,"before":have,"after":want})
    plan={"operation":"recover","snapshot":sid,"changes":changes,"conflicts":issues,
          "result":"CONFLICT" if issues else "PREVIEW"}
    if not issues:
        plan["fingerprint"]=digest(data_bytes([str(root),base,plan,file_hash(pending)]))
    return plan,(old,before,pending)

def recover(root,base,plan,bundle):
    old,files,pending=bundle
    for change in plan["changes"]:
        k=change["file"]
        p=inside(root,k)
        require((file_hash(p) if p.exists() else None)==change["before"],"恢复时检测到用户改动")
        if k in files:atomic(p,files[k],new=not p.exists())
        else:p.unlink()
    atomic(inside(root,base+"/manifest.json"),data_bytes(old))
    pending.unlink()
    return {"result":"RECOVERED","snapshot":plan["snapshot"],"changed":len(plan["changes"])}

def apply_plan(root,base,plan,bundle):
    old,previous,desired,source=bundle
    sid=stamp()
    prefix=base+"/snapshots/"+sid+"/"
    for k,b in previous.items():
        atomic(inside(root,prefix+"files/"+k),b,new=True)
    atomic(inside(root,prefix+"manifest.json"),data_bytes(old),new=True)
    pending=inside(root,base+"/pending.json")
    atomic(pending,data_bytes({"snapshot":sid,"before":digest(data_bytes(old)),"after":desired}),new=True)
    paths=[]
    try:
        for change in plan["changes"]:
            k=change["file"]
            p=inside(root,k)
            if k in previous:
                require(p.is_file() and file_hash(p)==old["files"][k],"目标已变动，停止操作")
            else:
                require(not p.exists(),"检测到新文件，停止操作")
            if k not in source:
                p.unlink()
            else:
                atomic(p,source[k],new=k not in previous)
            paths.append(k)
        if plan["operation"]!="backup":
            atomic(inside(root,base+"/manifest.json"),data_bytes(desired))
    except Exception:
        # Only reverse this run's exact writes. Preserve any later external edits.
        for k in reversed(paths):
            p=inside(root,k)
            if k in source and (not p.is_file() or file_hash(p)!=digest(source[k])):continue
            if k not in source and p.exists():continue
            if k in previous:atomic(p,previous[k])
            else:p.unlink(missing_ok=True)
        raise
    pending.unlink()
    return {"result":"APPLIED","operation":plan["operation"],"snapshot":sid,"changed":len(paths),
            "managed":len(desired["files"]),"version":desired["version"]}

def manage(project,a):
    source=payload()
    version=(ROOT/"VERSION").read_text(encoding="utf-8").strip()
    if a.cmd=="validate-skills":
        return {"result":"STRUCTURE_OK","version":version,"skills":len(SKILLS),"agents":len(ROLES),
                "payload_files":len(source),"note":"另用独立解析器检查 YAML、TOML 及调用行为"}
    user=a.scope=="user"
    root=Path.home().resolve() if user else project
    require(user or (root!=Path.home().resolve() and root.parent!=root),"项目级安装需要具体项目路径")
    base=".codex/devflow-state" if user else ".devflow-managed"
    if user and os.environ.get("CODEX_HOME"):
        require(Path(os.environ["CODEX_HOME"]).expanduser().resolve()==root/".codex","检测到自定义 CODEX_HOME，请先核对安装目标。")
    op=a.operation if a.cmd=="preview" else a.cmd
    def check():
        plan,bundle=inspect(root,base,op,source,version,a.snapshot)
        # A second discovery root must not shadow the personal installation.
        if user and op in ("install","update","rollback"):
            duplicates=[".codex/skills/"+n for n in SKILLS if inside(root,".codex/skills/"+n).exists()]
            if duplicates:
                plan["conflicts"]=sorted(set(plan["conflicts"]+duplicates))
                plan["result"]="CONFLICT"
                plan.pop("fingerprint",None)
        if a.cmd=="preview":
            plan["target"]=str(root)
            plan["state_dir"]=base
            plan["snapshot_effect"]="恢复至上次操作前" if op=="recover" else "同时新建操作前快照并保留受管清单"
        return plan,bundle
    plan,_=check()
    plan["scope"]=a.scope
    if a.cmd in ("preview","verify"):return plan
    require(plan["result"]=="PREVIEW" and a.confirm and a.confirm==plan.get("fingerprint"),"需先预览同一操作，核实授权后传入完整 --confirm 指纹")
    with lock(root,base+"/writer.lock"):
        plan,bundle=check()
        require(a.confirm==plan.get("fingerprint"),"目标或内容变化，请重新预览")
        if op=="recover":return recover(root,base,plan,bundle)
        if not plan["changes"] and op!="backup" and plan["from"]==plan["to"]:
            return {"result":"UNCHANGED","managed":plan["managed_before"]}
        return apply_plan(root,base,plan,bundle)
