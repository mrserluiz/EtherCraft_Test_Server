"""Exercise the public InvSeePlusPlus API on a disposable world only."""
import os
import subprocess
import zipfile
import yaml
import quarantine as q

original = q.f.run


def check(server, report, log, names, cross):
    original(server, report, log, names, cross)
    plugins = server / "plugins"
    libs = [*plugins.glob("*.jar"), *(server / "libraries").rglob("*.jar")]
    subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                    "-d", str(server), "scripts/InvProbe.java"], check=True)
    with zipfile.ZipFile(plugins / "InvProbe.jar", "w") as jar:
        jar.write(server / "InvProbe.class", "InvProbe.class")
        jar.writestr("plugin.yml", "name: InvProbe\nmain: InvProbe\nversion: '1'\n"
                     "api-version: '1.21'\ndepend: [InvSeePlusPlus]\n")
    for phase in ("WRITE", "READ"):
        (server / "phase.txt").write_text(phase)
        original(server, report, log, names + ["InvProbe"], cross)
        lines = log.read_text(errors="replace").splitlines()
        for line in lines:
            if "[InvProbe]" in line and not q.f.SENSITIVE.search(line):
                q.f.note(report, line[:180])
        if not any("[InvProbe] EC_INV_" + phase in line for line in lines):
            raise RuntimeError("Offline inventory verification missing")
        q.emit(offline_inventory=phase, emeralds=7)


q.f.run = check
os.environ["FOCUS"] = "InvSeePlusPlus"
raise SystemExit(q.main())
