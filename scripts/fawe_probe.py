"""Test only the internally built Paper artifact, never distribute it."""
import os
from pathlib import Path
import shutil
import subprocess
import zipfile
import quarantine as q


def main():
    jars = list(Path("upstream-fawe/worldedit-bukkit/build/libs").glob("*-Paper-*.jar"))
    if len(jars) != 1 or q.m.stack.descriptor_name(jars[0]) != "FastAsyncWorldEdit":
        raise RuntimeError("Expected one FAWE Paper runtime")
    q.f.scan_jar(jars[0])
    original = q.f.run

    def download(folder, label, mc, report):
        if label != "FAWE":
            raise ValueError(label)
        shutil.copyfile(jars[0], folder / "FAWE.jar")
        q.emit(experimental=jars[0].name, source="6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef")

    def verify(server, report, path, labels, cross):
        try:
            original(server, report, path, labels, cross)
        finally:
            text = path.read_text(errors="replace")
            for line in text.splitlines():
                if ("Bukkit adapter" in line or "Failed to load" in line or "at com.sk89q.worldedit.bukkit.adapter.impl.v26_4_1" in line) and not q.f.SENSITIVE.search(line):
                    q.f.note(report, line[:300])
        if "Using com.sk89q.worldedit.bukkit.adapter.impl.fawe.v26_4_1.PaperweightFaweAdapter as the Bukkit adapter" not in text:
            raise RuntimeError("Target adapter selection unverified")
        q.emit(target_adapter=True)

    def check(server, report, path, labels, cross):
        verify(server, report, path, labels, cross)
        libs = [jars[0], *(server / "libraries").rglob("*.jar")]
        subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                        "-d", str(server), "scripts/FaweProbe.java"], check=True)
        with zipfile.ZipFile(server / "plugins/FaweProbe.jar", "w") as jar:
            jar.write(server / "FaweProbe.class", "FaweProbe.class")
            jar.writestr("plugin.yml", "name: FaweProbe\nmain: FaweProbe\nversion: '1'\n"
                         "api-version: '1.21'\ndepend: [FastAsyncWorldEdit]\n")
        for phase in ("WRITE", "PERSIST_RESTORE"):
            if phase == "PERSIST_RESTORE":
                (server / "verify-restart").touch()
            verify(server, report, path, labels + ["FaweProbe"], cross)
            if "[FaweProbe] EC_FAWE_" + phase not in path.read_text(errors="replace"):
                q.emit(missing_marker=phase)
                raise RuntimeError("FAWE functional check failed")
            q.emit(verified=phase)

    q.m.select = lambda label: ("local", "EC-P022")
    q.f.modrinth = download
    q.f.run = check
    os.environ["FOCUS"] = "FAWE"
    return q.main()


if __name__ == "__main__":
    raise SystemExit(main())
