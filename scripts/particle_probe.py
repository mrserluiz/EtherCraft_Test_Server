"""Exercise official Particle with the existing legacy metrics Skript build."""
import os
from pathlib import Path
import shutil
import quarantine as q

batch = os.getenv("EC_EDIT")
mode = os.getenv("YAML_TEST")
download, select, run = q.f.modrinth, q.m.select, q.f.run


def fetch(folder, label, mc, report):
    if label == "FAWE" and batch:
        jar, = Path("upstream-fawe/worldedit-bukkit/build/libs").glob("*-Paper-*.jar")
        q.f.scan_jar(jar)
        if q.m.stack.descriptor_name(jar) != "FastAsyncWorldEdit":
            raise ValueError("Unexpected FAWE build")
        shutil.copyfile(jar, folder / "FAWE.jar")
        q.emit(experimental="EC-P024", batch=batch)
        return
    if label == "Skript-YAML" and mode == "upstream":
        jar, = Path("upstream-yaml/target").glob("skript-yaml-*.jar")
        q.f.scan_jar(jar)
        if q.m.stack.descriptor_name(jar).lower() != "skript-yaml":
            raise ValueError("Unexpected YAML build")
        shutil.copyfile(jar, folder / "Skript-YAML.jar")
        q.emit(experimental="Sashie e8b5504")
        return
    if label != "Skript":
        return download(folder, label, mc, report)
    jar, = [p for p in Path("upstream-skript/build/libs").glob("Skript-*.jar")
            if not any(k in p.name.lower() for k in ("source", "javadoc", "plain", "original", "api"))]
    q.f.scan_jar(jar)
    if q.m.stack.descriptor_name(jar) != "Skript":
        raise ValueError("Unexpected Skript build")
    shutil.copyfile(jar, folder / "Skript.jar")
    q.emit(experimental="72c7400 legacy bStats")


def probe(server, report, path, labels, cross):
    script = server / "plugins/Skript/scripts/testlab-probe.sk"
    for phase in ("WRITE", "READ"):
        template = Path("scripts/particle.sk").read_text()
        if mode == "local":
            template = Path("scripts/reflect-test.sk").read_text() + '        send "TESTLAB-SKRIPT-OK" to console\n'
        elif mode:
            yaml = Path("scripts/yaml-test.sk").read_text()
            if mode == "upstream":
                yaml = yaml.replace('            send "TESTLAB-SKRIPT-OK" to console', '')
                body = yaml + template.split("    trigger:\n")[1]
                template = Path("scripts/reflect-test.sk").read_text() + body.split("    trigger:\n")[1]
            else:
                template = yaml
        if batch:
            before, after = ("air", "gold_block") if phase == "WRITE" else ("gold_block", "air")
            edit = Path("scripts/skwe-probe.sk").read_text().split("    trigger:\n")[1]
            template = template.replace('            send "TESTLAB-SKRIPT-OK" to console', '')
            template += edit.replace("BEFORE", before).replace("AFTER", after)
        script.write_text(template.replace("PHASE", phase))
        try:
            run(server, report, path, labels, cross)
        finally:
            lines = path.read_text(errors="replace").splitlines()
            for i, line in enumerate(lines):
                if (any("testlab-probe.sk" in t for t in lines[max(0,i-3):i]) or any(k in line for k in ("EC_SKWE", "[Skript]", "EC_REFLECT", "EC_STORE", "EC_VECTOR", "EC_CIRCLE", "testlab-probe.sk", "Can't understand", "WARN]"))) and not q.f.SENSITIVE.search(line) and "://" not in line:
                    q.f.note(report, line[:220])
        if not any(("EC_STORE_" if mode == "local" else "EC_VECTOR_" if mode else "EC_CIRCLE_") + phase + "_OK" in line for line in lines):
            raise RuntimeError("Missing Particle marker")
        if mode == "upstream" and not any("EC_CIRCLE_" + phase + "_OK" in line for line in lines):
            raise RuntimeError("Missing Particle result")
        if mode == "upstream":
            for marker in ("EC_REFLECT_", "EC_STORE_"):
                if not any(marker + phase + "_OK" in line for line in lines):
                    raise RuntimeError("Missing " + marker + phase)
        if batch:
            if not any("EC_SKWE_" + phase + "_OK" in line for line in lines):
                raise RuntimeError("Missing WorldEdit result")
            if not any("Using com.sk89q.worldedit.bukkit.adapter.impl.fawe.v26_4_1.PaperweightFaweAdapter as the Bukkit adapter" in line for line in lines):
                raise RuntimeError("FAWE adapter not verified")
            q.emit(batch=batch, edit=phase, blocks=4)
        if any("NoSuchMethodException" in line for line in lines):
            raise RuntimeError("YAML linkage failed")
        q.emit(probe=mode or "circle", phase=phase)


q.m.CANDIDATES["Skript-Variables"] = ("skript-variables", "1.2.4-beta", "FyzHi2w3")
q.f.modrinth = fetch
q.m.select = lambda label: ("local", "legacy") if (label == "FAWE" and batch) or label == "Skript" or (label == "Skript-YAML" and mode == "upstream") else select(label)
q.f.run = probe
os.environ["FOCUS"] = "Skript,Skript-Particle,SkBee,LuckPerms,Skript-LuckPerms,Skript-Reflect,Skript-Variables,Skript-YAML"
if mode == "local":
    os.environ["FOCUS"] = "Skript,Skript-Reflect,Skript-Variables"
if mode == "release":
    os.environ["FOCUS"] = "Skript,Skript-YAML"
if batch:
    os.environ["FOCUS"] += ",FAWE,Skript-WorldEdit"
    if batch == "full":
        q.m.CANDIDATES["BetterStructures"] = ("betterstructures", "2.8.0", "Odb8cNql")
        os.environ["FOCUS"] += ",WorldGuard,BetterStructures,FastAsyncVoxelSniper,WorldEditSelectionViewer"
raise SystemExit(q.main())
