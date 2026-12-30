"""Exercise the public EssentialsSpawn API on a disposable world only."""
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
                    "-d", str(server), "scripts/SpawnProbe.java"], check=True)
    with zipfile.ZipFile(plugins / "SpawnProbe.jar", "w") as jar:
        jar.write(server / "SpawnProbe.class", "SpawnProbe.class")
        jar.writestr("plugin.yml", "name: SpawnProbe\nmain: SpawnProbe\nversion: '1'\n"
                     "api-version: '1.21'\ndepend: [Essentials, EssentialsSpawn]\n")
    for phase in ("WRITE", "READ"):
        if phase == "READ":
            (server / "verify-restart").touch()
        original(server, report, log, names + ["SpawnProbe"], cross)
        if "[SpawnProbe] EC_SPAWN_" + phase not in log.read_text(errors="replace"):
            raise RuntimeError("API check missing")
        groups = yaml.safe_load((plugins / "Essentials/spawn.yml").read_text())["spawns"]
        for group, xyz in (("default", (8.5, 98, -3.5)), ("ecgroup", (-7.5, 112, 5.5))):
            if tuple(groups[group][axis] for axis in "xyz") != xyz:
                raise RuntimeError("Stored spawn coordinates differ")
        q.emit(phase=phase, groups=2, fallback=True, orientation=True, disk_verified=True)


q.f.run = check
os.environ["FOCUS"] = "EssentialsX,EssentialsXChat,EssentialsXSpawn"
raise SystemExit(q.main())
