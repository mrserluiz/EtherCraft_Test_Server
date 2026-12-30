"""Disposable, console-only Geyser command check after an uninstrumented boot."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import zipfile

import quarantine as q

SOURCE = """
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
public final class BridgeProbe extends JavaPlugin {
    public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var sender = Bukkit.getConsoleSender();
            boolean handled = Bukkit.dispatchCommand(sender, "geyser help");
            var results = Bukkit.getServer().getCommandMap().tabComplete(sender, "geyser he");
            boolean suggested = results != null && results.contains("help");
            getLogger().info("EC_PROBE handled=" + handled + " suggested=" + suggested);
        }, 40L);
    }
}
"""


def install(server):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "BridgeProbe.java"
        src.write_text(SOURCE)
        libraries = list((server / "libraries").rglob("*.jar"))
        if not libraries:
            raise RuntimeError("No Paper runtime libraries for probe compilation")
        subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libraries)),
                        str(src)], check=True)
        with zipfile.ZipFile(server / "plugins/BridgeProbe.jar", "w") as jar:
            jar.write(src.with_suffix(".class"), "BridgeProbe.class")
            jar.writestr("plugin.yml", "name: BridgeProbe\nmain: BridgeProbe\nversion: '1'\n"
                         "api-version: '1.21'\ndepend: [Geyser-Spigot]\n")


def main():
    folder = Path("upstream-geyser/bootstrap/spigot/build/libs")
    candidates = [p for p in folder.glob("*.jar")
                  if not any(t in p.name.lower() for t in ("sources","javadoc","plain","original"))]
    with zipfile.ZipFile(singleton(candidates)) as z:
        if "plugin.yml" not in z.namelist():
            raise RuntimeError("Missing Geyser descriptor")
    binary = candidates[0]
    q.f.scan_jar(binary)
    official = q.f.geyser_plugin
    run = q.f.run

    def download(plugs, project, version, build, name, report):
        if project != "geyser":
            return official(plugs, project, version, build, name, report)
        shutil.copyfile(binary, plugs / (name + ".jar"))
        q.emit(experimental="Geyser 1e292fe + Cloud PR175 0f0700e")

    def probe(server, report, path, labels, cross):
        run(server, report, path, labels, cross)
        q.emit(stock_fixture="clean boot with experimental bridge")
        install(server)
        run(server, report, path, labels + ["BridgeProbe"], cross,
            console_checks=("cjb-bedrock status",))
        lines = path.read_text(errors="replace").splitlines()
        for line in lines:
            if any(key in line for key in ("BedrockExtension Status", "Floodgate:", "Geyser:", "NOT AVAILABLE")) and not q.f.SENSITIVE.search(line):
                q.f.note(report, line[:180])
        if not any("BedrockExtension Status" in line for line in lines):
            raise RuntimeError("Missing extension status")
        markers = [line.split("EC_PROBE ")[-1] for line in path.read_text(errors="replace").splitlines()
                   if "[BridgeProbe] EC_PROBE " in line]
        ok = markers == ["handled=true suggested=true"]
        q.emit(console_probe=ok, markers=markers)
        if not ok:
            raise RuntimeError("Missing Geyser dispatch or suggestion")

    q.f.geyser_plugin = download
    q.f.run = probe
    os.environ["FOCUS"] = "Geyser-Spigot,floodgate,CustomJukebox,JukeboxBedrock"
    combined = q.REPORT
    results = []
    for version, pin in (("3.7.1", "EpWDkaHk"), ("3.7.2", "gwm7xTBF")):
        q.m.CANDIDATES["CustomJukebox"] = ("bs-customjukebox", version, pin)
        q.REPORT = combined.with_name("triage-" + version + ".txt")
        try:
            results.append(q.main())
            q.emit(jukebox_version=version, result=results[-1])
        finally:
            if q.REPORT.exists():
                with combined.open("a") as output:
                    output.write(q.REPORT.read_text())
    return max(results)


def singleton(paths):
    if len(paths) != 1:
        raise RuntimeError("Expected one runtime jar")
    return paths[0]


if __name__ == "__main__":
    raise SystemExit(main())
