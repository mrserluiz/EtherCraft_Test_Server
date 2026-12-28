"""Disposable synthetic Multiverse upgrade + rollback rehearsal. No production data."""
from __future__ import annotations
import hashlib, importlib.util, os, re, shutil, subprocess, tempfile, time
from pathlib import Path
spec=importlib.util.spec_from_file_location("stack",Path(__file__).with_name("stable-stack.py"))
stack=importlib.util.module_from_spec(spec);spec.loader.exec_module(stack)
base=stack.base
base.scan_jar=stack.strict_scan
out=Path("test-output").resolve();out.mkdir(exist_ok=True)
report=out/"world-stack.txt";report.write_text("Synthetic world stack; production backup and actual inventories/authentication not tested.\n")
HOSTS={"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"}
ESS={
 "EssentialsX":("0ca91cd8bdc0f05cdfa38f3d891bb51638f499ed02448259d5d677f566e0347f","EssentialsX"),
 "EssentialsXChat":("8df0c8bcc070cf0595938c5097454f2eeb394edcb1de862c8bba6177997d9de8","EssentialsXChat"),
 "EssentialsXSpawn":("3b11106ea6d0ef1d977676df9a780e0be378302154a997c7da4aefa3691da064","EssentialsXSpawn"),
}
MV={
 "Multiverse-Core":("Multiverse/Multiverse-Core","5.9.0","multiverse-core","5eef63454113aa9a0fe1b2e7a624c24b6020b0cbd16f9b2575b102a8f719de1c"),
 "Multiverse-Inventories":("Multiverse/Multiverse-Inventories","5.3.7","multiverse-inventories","6e0c19a4bca45f8da1a231a3df0b8a9154708ea55d6fc0d8f4a2e3053b4d5a9f"),
}
OLD={
 "Multiverse-Core":("multiverse-core","AE07Zmsy"),
 "Multiverse-Inventories":("multiverse-inventories","86s1EwyC"),
 "Multiverse-Portals":("multiverse-portals","otf0vOqh"),
 "FAWE":("fastasyncworldedit","lmHhJ4ZF"),
}
def note(m):base.note(report,m)
def release(plugins,name,repo,ver,asset,sha):
    url=f"https://github.com/{repo}/releases/download/{ver}/{asset}"
    base.download(url,HOSTS,sha,"sha256",plugins/(name+".jar"),True)
    note(f"{name} {ver} SHA-256={sha}")
def public(plugins,name,slug,ver):
    p=base.api(f"https://api.modrinth.com/v2/project/{slug}","api.modrinth.com")
    assert p["slug"]==slug
    base.PUBLIC[name]=(p["id"],ver)
    base.modrinth(plugins,name,"26.3",report)
def digest_tree(root):
    data={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():raise RuntimeError("Unexpected symlink in snapshot")
        if p.is_file():
            h=hashlib.sha256()
            with p.open("rb") as f:
                while chunk:=f.read(1024*1024):h.update(chunk)
            data[p.relative_to(root).as_posix()]=h.hexdigest()
    return data
def run(server,phase,create=False):
    plugins=server/"plugins"
    names=[stack.descriptor_name(p) for p in plugins.glob("*.jar")]
    env={k:os.environ[k] for k in ("PATH","JAVA_HOME","LANG","LC_ALL","TZ") if k in os.environ};env["HOME"]=str(server)
    logpath=out/(phase+".log")
    with logpath.open("wb") as output:
        proc=subprocess.Popen(["java","-Xms512M","-Xmx3G","-jar","paper.jar","--nogui"],cwd=server,env=env,stdin=subprocess.PIPE,stdout=output,stderr=subprocess.STDOUT,text=True)
        def log():return logpath.read_text(errors="replace")
        def until(fn,why,seconds=90):
            deadline=time.monotonic()+seconds
            while time.monotonic()<deadline:
                if proc.poll() is not None:raise RuntimeError("Server exited: "+why)
                if fn():return
                time.sleep(.5)
            raise RuntimeError("Timeout: "+why)
        def cmd(s):
            proc.stdin.write(s+"\n");proc.stdin.flush()
        try:
            until(lambda:base.READY.search(log()),"startup",340)
            time.sleep(8)
            problems=base.check_output(log(),names,False)
            if problems:raise RuntimeError("; ".join(problems))
            assert base.java_status()["players"]["online"]==0
            if create:
                cmd("mv create lab_world normal")
                until(lambda:any("lab_world" in p.read_text(errors="replace") for p in plugins.rglob("worlds.yml")),"world config registration",150)
                time.sleep(4)
                cmd("execute in minecraft:lab_world run forceload add 0 0")
                time.sleep(4)
                cmd("execute in minecraft:lab_world run setblock 0 150 0 minecraft:emerald_block")
                time.sleep(3)
            cmd("mv info lab_world")
            cmd("execute in minecraft:lab_world if block 0 150 0 minecraft:emerald_block run say TESTLAB_WORLD_MARKER_OK")
            until(lambda:"TESTLAB_WORLD_MARKER_OK" in log(),"world block persistence",50)
            note("PASS "+phase+": all enable markers; synthetic world's emerald block read.")
            if base.ERROR.search(log()) or base.COMPAT_WARNING.search(log()):raise RuntimeError("ERROR or explicit compatibility warning")
            cmd("stop")
            if proc.wait(timeout=90)!=0 or "Stopping server" not in log():raise RuntimeError("Unclean shutdown")
            if base.ERROR.search(log()):raise RuntimeError("ERROR during shutdown")
            assert any("lab_world" in p.read_text(errors="replace") for p in plugins.rglob("worlds.yml"))
            note("PASS "+phase+": clean stop and world config persisted.")
        finally:
            if proc.poll() is None:
                try:cmd("stop");proc.wait(timeout=45)
                except Exception:
                    proc.terminate()
                    try:proc.wait(timeout=15)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
try:
    with tempfile.TemporaryDirectory(prefix="world-stack-") as tmp:
        root=Path(tmp);s=root/"server";s.mkdir();p=s/"plugins";p.mkdir()
        base.paper(s,"26.3",273,report)
        for name,(sha,asset) in ESS.items():
            release(p,name,"EssentialsX/Essentials","2.22.1",asset+"-2.22.1.jar",sha)
        for name,(slug,ver) in OLD.items():public(p,name,slug,ver)
        public(p,"LuckPerms","luckperms","kDV5uNjT")
        base.prepare(s,(),False)
        run(s,"baseline-273",True)
        snapshot=root/"checkpoint";shutil.copytree(s,snapshot)
        manifest=digest_tree(s)
        assert digest_tree(snapshot)==manifest
        note("PASS: full synthetic stopped-server snapshot verified ("+str(len(manifest))+" files).")
        (s/"paper.jar").unlink();base.paper(s,"26.3",278,report)
        for name,(repo,ver,asset,sha) in MV.items():
            (p/(name+".jar")).unlink()
            release(p,name,repo,ver,asset+"-"+ver+".jar",sha)
        run(s,"candidate-278")
        run(s,"candidate-278-restart")
        # Restore snapshot into a new directory; never overwrite production.
        restored=root/"restored";shutil.copytree(snapshot,restored)
        assert digest_tree(restored)==manifest
        note("PASS: restored copy matches every original synthetic SHA-256.")
        run(restored,"rollback-273")
        note("PASS: synthetic world upgrade/restart/rollback; real worlds, custom generators, player inventory and portals remain untested in this stack.")
except Exception as e:
    note("FAIL: "+type(e).__name__+": "+(str(e) if not base.SENSITIVE.search(str(e)) else "[redacted]"))
    raise SystemExit(1)
