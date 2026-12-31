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
    select_official = q.m.select
    download_official = q.f.modrinth

    skript = os.environ.get("FAWE_PROFILE") == "skript"
    def download(folder, label, mc, report):
        if skript and label == "Skript":
            candidates = [p for p in Path("upstream-skript/build/libs").glob("Skript-*.jar")
                          if not any(t in p.name.lower() for t in ("sources","javadoc","plain","original","api"))]
            if len(candidates) != 1 or q.m.stack.descriptor_name(candidates[0]) != "Skript":
                raise RuntimeError("Expected one Skript runtime")
            q.f.scan_jar(candidates[0])
            shutil.copyfile(candidates[0], folder / "Skript.jar")
            q.emit(experimental=candidates[0].name, source="72c740067ca37fce2f975a3f3be0ebc182911660")
            return
        if label != "FAWE":
            if label == "WorldEdit":
                raise ValueError("Do not mix WorldEdit with FAWE")
            return download_official(folder, label, mc, report)
        shutil.copyfile(jars[0], folder / "FAWE.jar")
        q.emit(experimental=jars[0].name, source="6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef")

    def verify(server, report, path, labels, cross, commands=()):
        try:
            original(server, report, path, labels, cross, console_checks=commands)
        finally:
            text = path.read_text(errors="replace")
            for line in text.splitlines():
                if ("[StructureProbe]" in line or "[TerrainProbe]" in line or "Bukkit adapter" in line or "Failed to load" in line or "at com.sk89q.worldedit.bukkit.adapter.impl.v26_4_1" in line) and not q.f.SENSITIVE.search(line):
                    q.f.note(report, line[:300])
        if "Using com.sk89q.worldedit.bukkit.adapter.impl.fawe.v26_4_1.PaperweightFaweAdapter as the Bukkit adapter" not in text:
            raise RuntimeError("Target adapter selection unverified")
        q.emit(target_adapter=True)

    def check(server, report, path, labels, cross):
        verify(server, report, path, labels, cross)
        libs = [jars[0], server / "plugins/WorldGuard.jar", *(server / "libraries").rglob("*.jar")]
        subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                        "-d", str(server), "scripts/FaweProbe.java"], check=True)
        with zipfile.ZipFile(server / "plugins/FaweProbe.jar", "w") as jar:
            jar.write(server / "FaweProbe.class", "FaweProbe.class")
            jar.writestr("plugin.yml", "name: FaweProbe\nmain: FaweProbe\nversion: '1'\n"
                         "api-version: '1.21'\ndepend: [FastAsyncWorldEdit, WorldGuard]\n")
        for phase in ("WRITE", "PERSIST_RESTORE"):
            if phase == "PERSIST_RESTORE":
                (server / "verify-restart").touch()
            verify(server, report, path, labels + ["FaweProbe"], cross)
            if "[FaweProbe] EC_FAWE_" + phase not in path.read_text(errors="replace"):
                q.emit(missing_marker=phase)
                raise RuntimeError("FAWE functional check failed")
            if "[FaweProbe] EC_WG_" + phase not in path.read_text(errors="replace"):
                raise RuntimeError("Missing WorldGuard check")
            q.emit(verified=phase, components=["FAWE", "WorldGuard"])

    q.m.select = lambda label: ("local", "EC-P024") if label == "FAWE" else select_official(label)
    q.f.modrinth = download
    if os.environ.get("FAWE_PROFILE") == "structures":
        import hashlib
        q.m.CANDIDATES["BetterStructures"] = ("betterstructures", "2.8.0", "Odb8cNql")

        def structures(server, report, path, labels, cross):
            config = server / "plugins/BetterStructures/config.yml"
            hashes = []
            verify(server, report, path, labels, cross)
            libs = [jars[0], server / "plugins/BetterStructures.jar", *(server / "libraries").rglob("*.jar")]
            subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                            "-d", str(server), "scripts/StructureProbe.java"], check=True)
            with zipfile.ZipFile(server / "plugins/StructureProbe.jar", "w") as jar:
                jar.write(server / "StructureProbe.class", "StructureProbe.class")
                jar.writestr("plugin.yml", "name: StructureProbe\nmain: StructureProbe\nversion: '1'\n"
                             "api-version: '1.21'\ndepend: [FastAsyncWorldEdit, BetterStructures]\n")
            for phase in ("WRITE", "READ"):
                if phase == "READ":
                    (server / "read-structure").touch()
                marker = "EC_STRUCTURE_" + phase + "_UNLOADED"
                def wait_structure():
                    import time
                    for _ in range(100):
                        log = path.read_text(errors="replace")
                        if marker in log or "IllegalStateException" in log:
                            break
                        time.sleep(1)
                    yield "plugins"
                verify(server, report, path, labels + ["StructureProbe"], cross, wait_structure())
                log = path.read_text(errors="replace")
                if marker not in log or (phase == "WRITE" and "EC_STRUCTURE_CALLBACK" not in log):
                    raise RuntimeError("Structure verification failed " + phase)
                for line in path.read_text(errors="replace").splitlines():
                    if ("reload" in line.lower() or "WARN]" in line) and not q.f.SENSITIVE.search(line) and "://" not in line:
                        q.f.note(report, line[:210])
                if not config.is_file() or not config.stat().st_size:
                    raise RuntimeError("Missing configuration")
                hashes.append(hashlib.sha256(config.read_bytes()).hexdigest())
                q.emit(config_sha256=hashes[-1])
            if hashes[0] != hashes[1]:
                raise RuntimeError("Configuration changed on restart")
        q.f.run = structures
        os.environ["FOCUS"] = "FAWE,BetterStructures"
        return q.main()
    if os.environ.get("FAWE_PROFILE") == "terrain":
        def terrain(server, report, path, labels, cross):
            verify(server, report, path, labels, cross)
            libs = [jars[0], *(server / "libraries").rglob("*.jar")]
            subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                            "-d", str(server), "scripts/TerrainProbe.java",
                            "ether-nms/src/main/java/dev/ethercraft/nms/EtherNms.java"], check=True)
            with zipfile.ZipFile(server / "plugins/TerrainProbe.jar", "w") as jar:
                nms = "dev/ethercraft/nms/EtherNms.class"
                jar.write(server / nms, nms)
                jar.write(server / "TerrainProbe.class", "TerrainProbe.class")
                jar.writestr("plugin.yml", "name: TerrainProbe\nmain: TerrainProbe\nversion: '1'\n"
                             "api-version: '1.21'\ndepend: [FastAsyncWorldEdit]\n")
            def wait_for_regen():
                import time
                for _ in range(70):
                    if "EC_TERRAIN_BOUNDARY=" in path.read_text(errors="replace"):
                        break
                    time.sleep(1)
                yield "plugins"
            verify(server, report, path, labels + ["TerrainProbe"], cross, wait_for_regen())
            log = path.read_text(errors="replace")
            required = ("CONTROL", "PALETTE", "RAW_RESTORE", "BIOME", "WATER", "LAVA", "RESTORE", "REGEN", "BOUNDARY")
            if not all("[TerrainProbe] EC_TERRAIN_" + k + "=true" in log for k in required):
                raise RuntimeError("Incomplete terrain verification")
        q.f.run = terrain
        os.environ["FOCUS"] = "FAWE"
        return q.main()
    if os.environ.get("FAWE_PROFILE") in ("undo", "cells"):
        def undo(server, report, path, labels, cross):
            verify(server, report, path, labels, cross)
            libs = [jars[0], *(server / "libraries").rglob("*.jar")]
            subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                            "-d", str(server), "scripts/UndoProbe.java",
                            "ether-nms/src/main/java/dev/ethercraft/nms/EtherNms.java"], check=True)
            with zipfile.ZipFile(server / "plugins/UndoProbe.jar", "w") as jar:
                nms = "dev/ethercraft/nms/EtherNms.class"
                jar.write(server / nms, nms)
                jar.write(server / "UndoProbe.class", "UndoProbe.class")
                jar.writestr("plugin.yml", "name: UndoProbe\nmain: UndoProbe\nversion: '1'\n"
                             "api-version: '1.21'\ndepend: [FastAsyncWorldEdit]\n")
            def wait_for_undo():
                import time
                for _ in range(70):
                    log = path.read_text(errors="replace")
                    if "EC_UNDO_RESTORED_4" in log or "Exception" in log.split("EC_UNDO_AIR_512")[-1] and "EC_UNDO_AIR_512" in log:
                        break
                    time.sleep(1)
                yield "plugins"
            verify(server, report, path, labels + ["UndoProbe"], cross, wait_for_undo())
            log = path.read_text(errors="replace")
            markers = [line.split("EC_UNDO_")[-1] for line in log.splitlines()
                       if "[UndoProbe] EC_UNDO_" in line]
            q.emit(undo=markers)
            if markers != ["INITIAL_512", "GOLD_512", "AIR_512", "REGEN_4", "RESTORED_4"]:
                raise RuntimeError("Native undo not confirmed")
            if os.environ.get("FAWE_PROFILE") == "cells":
                (server / "plugins/UndoProbe.jar").rename(server / "UndoProbe.jar")
                subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                                "-d", str(server), "scripts/BiomeProbe.java"], check=True)
                with zipfile.ZipFile(server / "plugins/BiomeProbe.jar", "w") as jar:
                    jar.write(server / "BiomeProbe.class", "BiomeProbe.class")
                    jar.writestr("plugin.yml", "name: BiomeProbe\nmain: BiomeProbe\nversion: '1'\n"
                                 "api-version: '1.21'\ndepend: [FastAsyncWorldEdit]\n")
                for phase in ("WRITE", "RESTORE", "FINAL"):
                    (server / "biome-phase").write_text(phase)
                    verify(server, report, path, labels + ["BiomeProbe"], cross)
                    if "[BiomeProbe] EC_CELL_" + phase not in path.read_text(errors="replace"):
                        raise RuntimeError("Biome phase failed " + phase)
                    q.emit(biome_phase=phase, section_size=4096, cell_size=64)
        q.f.run = undo
        os.environ["FOCUS"] = "FAWE"
        return q.main()
    if skript:
        q.m.select = lambda label: ("local", label) if label in ("FAWE", "Skript") else select_official(label)
        def skwe(server, report, path, labels, cross):
            template = Path("scripts/skwe-probe.sk").read_text()
            script = server / "plugins/Skript/scripts/testlab-probe.sk"
            for phase, before, after in (("WRITE", "air", "gold_block"),
                                         ("RESTORE", "gold_block", "air")):
                script.write_text(template.replace("BEFORE", before).replace("AFTER", after)
                                  .replace("PHASE", phase))
                try:
                    verify(server, report, path, labels, cross)
                finally:
                    log = path.read_text(errors="replace")
                    for line in log.splitlines():
                        if ("EC_SKWE" in line or "testlab-probe.sk" in line or "Can't understand" in line) and not q.f.SENSITIVE.search(line):
                            q.f.note(report, line[:250])
                if f"EC_SKWE_{phase}_OK" not in log:
                    raise RuntimeError("Missing addon result")
                q.emit(skwe=phase, blocks=4)
        q.f.run = skwe
        os.environ["FOCUS"] = "FAWE,Skript,Skript-WorldEdit"
        if os.environ.get("FAWE_CONSUMERS") == "all":
            os.environ["FOCUS"] += ",WorldGuard,BetterStructures,FastAsyncVoxelSniper,WorldEditSelectionViewer"
        return q.main()
    q.f.run = check
    os.environ["FOCUS"] = "FAWE,WorldGuard"
    result = q.main()
    if result:
        return result
    q.REPORT.rename(q.OUT / "fawe-worldguard.txt")
    q.f.run = verify
    os.environ["FOCUS"] += ",BetterStructures,FastAsyncVoxelSniper,WorldEditSelectionViewer"
    return q.main()


if __name__ == "__main__":
    raise SystemExit(main())
