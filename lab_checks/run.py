#!/usr/bin/env python3
"""Phase-aware repository checks; failure/empty suite is never acceptance."""
import json, os, pathlib, subprocess, sys, tempfile, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"lab_checks/control.json").read_text(encoding="utf-8"))
def fail(msg): raise SystemExit(msg)
def path(name):
    p=(ROOT/name).resolve()
    if not p.is_relative_to(ROOT): fail("Path escapes repository: "+name)
    return p
def evidence():
    for name in CFG["required_evidence"]:
        p=path(name)
        if not p.is_file() or not p.read_bytes().strip(): fail("Missing/empty evidence: "+name)
    if CFG["mode"]=="documentation":
        tracked=subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().split("\0")
        added=[p for p in tracked if p and pathlib.Path(p).suffix.lower() in {".py",".js",".ts",".java",".go",".rs",".cpp",".c",".cs",".ipynb",".html",".jsx",".tsx",".sh",".rb",".php"} and not p.startswith("lab_checks/") and p not in CFG["existing_executables"]]
        if added: fail("New executable scope needs updated tailoring and real test gates: "+str(added))
    if not CFG["phase_gate"].strip(): fail("Missing phase gate")
    print("Evidence presence and phase checks passed; not evidence of process completion.")
def suites(kind):
    entries=CFG["suites"].get(kind,[])
    if not entries: fail("No selected suite for "+kind)
    for idx,entry in enumerate(entries):
        cwd=path(entry["cwd"])
        if not cwd.is_dir(): fail("Missing suite working directory")
        with tempfile.TemporaryDirectory() as tmp:
            report=pathlib.Path(tmp)/"junit.xml"
            env=dict(os.environ)
            env["PYTHONPATH"]=str(cwd)+os.pathsep+str(cwd.parent)+os.pathsep+str(ROOT)
            env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"]="1"
            cmd=[sys.executable,"-m","pytest","-q","--junitxml",str(report)]+entry["args"]
            print(kind,entry,flush=True)
            result=subprocess.run(cmd,cwd=cwd,env=env,timeout=600)
            if result.returncode or not report.is_file(): fail("Suite failed: "+str(entry))
            cases=list(ET.parse(report).iter("testcase"))
            if not cases or all(x.find("skipped") is not None for x in cases): fail("Zero executed tests: "+str(entry))
            print("Executed",sum(x.find("skipped") is None for x in cases),"of",len(cases))
def main():
    if len(sys.argv)!=2: fail("Select evidence, unit, integration, regression, or browser")
    kind=sys.argv[1]
    if kind=="evidence": evidence()
    elif kind in ("unit","integration","regression") and CFG["mode"]=="software": suites(kind)
    elif kind=="browser" and CFG["mode"]=="browser":
        subprocess.run([sys.executable,str(ROOT/"lab_checks/browser_smoke.py")],cwd=ROOT,check=True,timeout=120)
    else: fail("Invalid check for selected project phase")
if __name__=="__main__": main()
