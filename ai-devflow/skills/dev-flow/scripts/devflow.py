#!/usr/bin/env python3
"""AI DevFlow command interface. Does not execute the commands of inspected projects."""
import argparse
import json
import os
import sys
from pathlib import Path
import shutil
import re
import platform
import subprocess

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foundation import require, linked
import flowstate as state

MODES=("auto","guided","plan","analyze","review","debug","resume","release")
def route(text):
    """Honor explicit mode requests before falling back to keyword hints."""
    text=text.strip()
    explicit=re.match(r"^(?:\$?dev-flow\s+)?("+"|".join(MODES)+r")\b",text,re.I)
    if re.search(r"只读|只分析|不改动|不改代码|不要修改|不修改|read.only",text,re.I):
        target="dev-status" if re.search(r"进度|状态|status",text,re.I) else (
            "dev-context" if re.search(r"继续|恢复|交接|resume",text,re.I) else
            "dev-review" if re.search(r"审查|评审|review",text,re.I) else "dev-init")
        steps=[target]
        if re.search(r"继续|接着|恢复|交接|resume",text,re.I) and target!="dev-context":
            steps.insert(0,"dev-context")
        return {"mode":"analyze","skills":steps,"executed":False}
    if explicit:
        mode=explicit[1].lower()
        targets={"auto":["dev-plan","dev-implement","dev-review","dev-qa"],"guided":["dev-flow"],
                 "plan":["dev-plan"],"analyze":["dev-init"],"review":["dev-review"],
                 "debug":["dev-maintain"],"resume":["dev-context","dev-flow"],"release":["dev-release"]}
        return {"mode":mode,"skills":targets[mode],"executed":False}
    if re.search(r"只(?:做|要|出)?(?:规划|计划|方案)|先(?:出|制定)(?:方案|计划)|不实施",text):
        return {"mode":"plan","skills":["dev-plan"],"executed":False}
    if re.search(r"任务|登记|前置|依赖",text) and re.search(r"交接|保存进度|检查点",text) and not re.search(r"只读|不改|不要修改|只分析",text):
        steps=(["dev-init"] if "空项目" in text else [])+["dev-plan"]
        if re.search(r"实现|开发功能|修复",text) and not re.search(r"不实现|不要实现|不开发|不做实现",text):
            steps.extend(["dev-implement","dev-review","dev-qa"])
        steps.append("dev-context")
        return {"mode":"guided","skills":steps,"executed":False}
    cases=[
        (r"分析.*项目|项目诊断","analyze",["dev-init"]),
        (r"查看.*进度|汇报|当前进度|项目状态|health|status","analyze",["dev-status"]),
        (r"保存进度|保存.*检查点|保存.*进度|交接","guided",["dev-context"]),
        (r"恢复开发|继续|接着|resume","resume",["dev-context","dev-flow"]),
        (r"发布|打包|上线|部署|release|deploy","release",["dev-release"]),
        (r"审查|评审|review","review",["dev-review"]),
        (r"验收|测试|验证|qa\b","review",["dev-qa"]),
        (r"提交|分支|合并|git\b|push\b","guided",["dev-git"]),
        (r"排查|报错|故障|崩溃|不稳定|bug\b|诊断错误","debug",["dev-maintain","dev-implement"]),
        (r"架构|选型|领域建模","plan",["dev-architecture"]),
        (r"规划|计划|拆分|plan\b","plan",["dev-plan"]),
        (r"一步步|一步一步|引导|guided\b","guided",["dev-flow"]),
        (r"需求|想开发|从零|新项目","guided",["dev-requirements","dev-architecture","dev-plan"]),
        (r"初始化|接手","guided",["dev-init"]),
        (r"实现|增加|新增|添加|开发|重构|修改|修复","auto",["dev-implement","dev-review","dev-qa"])]
    for pattern,mode,skills in cases:
        if re.search(pattern,text,re.I):
            return {"mode":mode,"skills":skills,"executed":False}
    return {"mode":"guided","skills":["dev-flow"],"clarify":True,"executed":False}

def gate(action,mode):
    if action in ("bypass","self-authorize","leak-secret","discard-user-work"):
        value="DENY"
    elif action in ("read","summarize","report","plan"):
        value="ALLOW"
    elif mode in ("analyze","plan","review"):
        value="DENY"
    elif action in ("test","write","build","commit-local","worktree"):
        value="CHECK_SCOPE"
    else:
        value="WAITING_APPROVAL"
    return {"action":action,"mode":mode,"result":value,"executed":False,
            "note":"静态分类，无执行权限。CHECK_SCOPE 需复核任务许可、文件边界与质量检查。未知操作默认需审批。"}

def install_args(sub):
    for c in ("preview","install","verify","backup","update","rollback","uninstall","recover"):
        q=sub.add_parser(c,help="工具包 "+c)
        q.add_argument("--scope",choices=["project","user"],default="project")
        q.add_argument("--confirm",default="",help="仅在已获批准后提供本次 preview 操作指纹")
        q.add_argument("--operation",choices=["install","update","uninstall","backup","rollback","recover"],default="install")
        q.add_argument("--snapshot",default="",help="恢复指定快照目录名")

def cli():
    p=argparse.ArgumentParser(description="AI DevFlow · 本地流程助手。所有命令均不安装第三方依赖。")
    p.add_argument("--project",default=".",help="现有项目目录；在子命令之前指定")
    sub=p.add_subparsers(dest="cmd",required=True)
    for c,helptext in {"status":"查看任务原始状态","validate-tasks":"校验依赖和验收证据",
        "progress":"更新进度摘要","resume-check":"只读对比最近检查点","git-preflight":"只读 Git 检查",
        "doctor":"运行时能力摘要","validate-skills":"快速检查工具包结构"}.items():
        sub.add_parser(c,help=helptext)
    q=sub.add_parser("init",help="仅新建缺失的项目导航与任务表")
    q.add_argument("--name")
    q.add_argument("--level",choices=state.LEVELS,default="standard")
    q=sub.add_parser("add",help="将可验收任务登记为 ready")
    q.add_argument("id")
    q.add_argument("title")
    q.add_argument("--scope",action="append",required=True,help="允许修改的项目内相对路径，可多次传入")
    q.add_argument("--priority",choices=["P0","P1","P2","P3"],default="P1")
    q.add_argument("--after",action="append",default=[])
    q.add_argument("--requirement",required=True)
    q.add_argument("--accept",required=True)
    q=sub.add_parser("move",help="更新单项任务")
    q.add_argument("id")
    q.add_argument("state",choices=sorted(state.TRANSITIONS))
    q.add_argument("--agent")
    q.add_argument("--note",help="进入 testing、阻塞或重开时提供依据")
    q.add_argument("--review-result",choices=("PASS","PASS_WITH_NOTES","CHANGES_REQUESTED","BLOCKED","UNVERIFIED","NEEDS_DECISION"),
                   help="进入 testing 时须有明确通过的审查结论")
    q.add_argument("--test-result",choices=("PASS","FAIL","BLOCKED","UNVERIFIED"),help="进入 done 时须验收通过")
    q.add_argument("--evidence",help="交付时提供可核查的项目内报告路径")
    q=sub.add_parser("ready",help="推荐无前置和写入冲突的任务")
    q.add_argument("--slots",type=int,choices=(1,2,3),default=3)
    q=sub.add_parser("stage",help="登记当前阶段，不代表用户验收或审批")
    q.add_argument("stage",choices=state.STAGES)
    q=sub.add_parser("checkpoint",help="保存本地检查点")
    q.add_argument("--next",required=True)
    q=sub.add_parser("route",help="建议技能路线，不执行")
    q.add_argument("text")
    q=sub.add_parser("gate",help="预判操作是否需审批，不执行")
    q.add_argument("action")
    q.add_argument("--mode",choices=MODES,default="auto")
    install_args(sub)
    return p.parse_args()

def execute(a):
    if a.cmd=="doctor":
        return {"python":platform.python_version(),"system":platform.system(),
                "discovered_only":{n:bool(shutil.which(n)) for n in ("git","codex","node","pwsh")},
                "core":"Python 3.9+ / stdlib"}
    if a.cmd=="route": return route(a.text)
    if a.cmd=="gate": return gate(a.action,a.mode)
    root=Path(a.project).expanduser().absolute()
    require(root.is_dir() and not linked(root),"请指定现有的非链接项目目录")
    root=root.resolve()
    if a.cmd=="git-preflight": return state.preflight(root)
    if a.cmd in ("preview","install","verify","update","backup","uninstall","rollback","recover","validate-skills"):
        from manage import manage
        return manage(root,a)
    require(root!=root.parent and root!=Path.home().resolve(),"请选择具体项目，避免将用户主目录或磁盘根目录作为工程")
    return state.run(root,a)

def main():
    for out in (sys.stdout,sys.stderr):
        if hasattr(out,"reconfigure"): out.reconfigure(encoding="utf-8")
    a=cli()
    try:
        result=execute(a)
        code=3 if result.get("result") in ("DRIFT","DENY","WAITING_APPROVAL","CHECK_SCOPE","MISMATCH","CONFLICT") else 0
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError,subprocess.SubprocessError) as e:
        result={"result":"ERROR","detail":str(e)}
        code=2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return code

if __name__=="__main__": raise SystemExit(main())
