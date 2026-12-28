"""Server-side GP listener integration only, no real client gameplay approval."""
from __future__ import annotations
import hashlib, importlib.util, json, os, subprocess, sys, tempfile, uuid
from pathlib import Path
spec=importlib.util.spec_from_file_location("stack",Path(__file__).with_name("stable-stack.py"))
stack=importlib.util.module_from_spec(spec);spec.loader.exec_module(stack)
base=stack.base
source=Path(__file__).resolve().parent/"gp-probe"
out=Path("test-output").resolve();out.mkdir(exist_ok=True)
report=out/"gp-probe.txt";report.write_text("Synthetic PlayerInteractEvents on actual localhost Player instances; not client input or block animation.\n")
build=int(sys.argv[1])
env={k:os.environ[k] for k in ("PATH","JAVA_HOME","LANG","LC_ALL","TZ","NODE_PATH") if k in os.environ}
def offline_uuid(name):
    return str(uuid.UUID(bytes=hashlib.md5(("OfflinePlayer:"+name).encode()).digest(),version=3))
try:
    with tempfile.TemporaryDirectory(prefix="gp-probe-") as d:
        s=Path(d);plugins=s/"plugins";plugins.mkdir()
        env["HOME"]=str(s)
        base.scan_jar=stack.strict_scan
        base.paper(s,"26.3",build,report)
        base.prepare(s,(),False)
        base.run(s,report,out/"warm.log",(),False)
        (s/"plugins/GriefPreventionData").mkdir(exist_ok=True)
        (s/"plugins/GriefPreventionData/config.yml").write_text("GriefPrevention:\n  Claims:\n    Mode:\n      synthetic-world: Survival\n    LockWoodenDoors: true\n    LockTrapDoors: true\n    LockFenceGates: true\n    InitialBlocks: 1000\n")
        base.PUBLIC["ViaBackwards"]=("NpvuJQoq","dEwi3U1a")
        for name in ("GriefPrevention","ViaVersion","ViaBackwards"):
            base.modrinth(plugins,name,"26.3",report)
        cp=os.pathsep.join(str(p) for root in (s/"libraries",s/"versions",plugins) for p in root.rglob("*.jar"))
        assert cp,"Paper libs not found"
        classes=s/"classes";classes.mkdir()
        subprocess.run(["javac","-cp",cp,"-d",str(classes),str(source/"ProtectionProbe.java")],check=True,env=env)
        (classes/"plugin.yml").write_text((source/"plugin.yml").read_text())
        probe=plugins/"ProtectionProbe.jar"
        subprocess.run(["jar","--create","--file",str(probe),"-C",str(classes),"."],check=True,env=env)
        stack.strict_scan(probe)
        prop=s/"server.properties";prop.write_text(prop.read_text().replace("online-mode=true","online-mode=false")+"enforce-secure-profile=false\n")
        (s/"whitelist.json").write_text(json.dumps([{"name":n,"uuid":offline_uuid(n)} for n in ("LabOwner","LabVisitor")]))
        rc=subprocess.run(["node",str(source/"client.cjs"),str(s),str(report),str(out/"gp-probe.log")],env=env,timeout=480).returncode
        sys.exit(rc)
except Exception as e:
    base.note(report,"FAIL: "+type(e).__name__+": "+(str(e) if not base.SENSITIVE.search(str(e)) else "[redacted]"))
    sys.exit(1)
