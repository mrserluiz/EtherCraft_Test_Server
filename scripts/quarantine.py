"""Sequential, synthetic Paper triage. A reduced set can never certify the stack."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import subprocess
import zipfile
import yaml
from quarantine_sources import m

f = m.f
f.COMPAT_WARNING = re.compile(m.VIA_WARN.pattern + "|" + m.BRIG.pattern, re.I)
OUT = Path("test-output")
REPORT = OUT / "triage.txt"
BRIDGE = {"Geyser-Spigot": ("geyser", "2.13.0-SNAPSHOT", 1359),
          "floodgate": ("floodgate", "2.2.5-SNAPSHOT", 143)}
CATALOG = set(m.PROFILES["expanded-all-original-deps"][0]) | BRIDGE.keys()


def emit(**record):
    f.note(REPORT, json.dumps(record, sort_keys=True))


def dependencies(jar):
    with zipfile.ZipFile(jar) as z:
        key = "paper-plugin.yml" if "paper-plugin.yml" in z.namelist() else "plugin.yml"
        data = yaml.safe_load(z.read(key))
    required = set(data.get("depend") or [])
    if key == "paper-plugin.yml":
        sections = data.get("dependencies") or {}
        if isinstance(sections, list):
            for entry in sections:
                if isinstance(entry, str):
                    required.add(entry)
                elif entry.get("required", True):
                    required.add(entry["name"])
        else:
            for section in sections.values():
                required.update(n for n, v in section.items() if (v or {}).get("required", True))
    return required, set(data.get("provides") or [])


def closure(seeds, edges):
    result = set(seeds)
    while True:
        more = set().union(*(edges.get(k, set()) for k in result)) - result
        if not more:
            return result
        result.update(more)


def suspect(log, active):
    # Only use the fatal section. An unrelated enable error is not attribution.
    fatal = re.split(r"Encountered an unexpected exception|Exception in server tick loop|"
                     r"Failed to start the minecraft server", log, flags=re.I)
    if len(fatal) == 1 or re.search(r"OutOfMemoryError|No space left|Address already in use", log):
        return None
    trace = fatal[-1].split("Stopping server")[0][:12000]
    hits = {k for k in active if re.search(r"(?<![\w.-])" + re.escape(k) + r"\.jar\b", trace, re.I)}
    if "FAWE" in active and "com.sk89q.worldedit.extension.platform.NoCapablePlatformException" in trace:
        hits.add("FAWE")  # also reproduced alone in job 163176726045
    return next(iter(hits)) if len(hits) == 1 else None


def chunky_probe(server, path, labels):
    import time

    def commands(resume):
        if resume:
            yield "chunky continue"
        else:
            yield "chunky center 8192 8192"
            yield "chunky radius 1024"
            yield "chunky start"
        time.sleep(15)
        yield "chunky progress"
        time.sleep(2)
        yield "chunky pause"

    previous = 0
    for resume in (False, True):
        f.run(server, REPORT, path, labels, False, console_checks=commands(resume))
        log = path.read_text(errors="replace")
        for line in log.splitlines():
            if "Chunky" in line and not f.SENSITIVE.search(line):
                f.note(REPORT, line[:190])
        files = [p for p in server.rglob("*.properties") if "tasks" in p.parts and "chunky" in str(p).lower()]
        emit(task_files=[str(p.relative_to(server)) for p in files])
        if len(files) != 1:
            raise RuntimeError("Expected one Chunky checkpoint")
        data = files[0].read_bytes()
        match = re.search(rb"(?im)^chunks=(\d+)", data)
        count = int(match[1]) if match else None
        emit(resume=resume, chunks=count, checkpoint_sha256=hashlib.sha256(data).hexdigest())
        marker = "Task continuing for" if resume else "Task started in"
        if marker not in log or "Task paused for" not in log or not count or count <= previous:
            raise RuntimeError("Chunky progress or pause not verified")
        previous = count


def main():
    os.umask(0o077)
    OUT.mkdir(exist_ok=True)
    REPORT.write_text("")
    m.REPORT = REPORT
    selection = os.environ.get("FOCUS", "")
    if not selection and os.environ.get("GITHUB_EVENT_NAME") == "push":
        request = Path("scripts/quarantine-focus.txt")
        selection = request.read_text().split("#")[0].strip() if request.exists() else ""
    focus = {k.strip() for k in selection.split(",") if k.strip()}
    if focus - CATALOG:
        raise ValueError("Unknown focus label")
    emit(target=108, catalog=len(CATALOG), focus=sorted(focus), paper="26.4.1 #93")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        jars = root / "inputs"
        jars.mkdir()
        f.paper(root, m.MC, m.BUILD, REPORT)
        names, providers, required = {}, {}, {}
        # Resolve focused downloads lazily. Verify every fetched descriptor again.
        lookup = {k.lower(): k for k in CATALOG}
        for line in Path("docs/EC-52727055178.tsv").read_text().splitlines()[1:]:
            label, descriptor, *_ = line.split("\t")
            if label in CATALOG:
                lookup[descriptor.lower()] = label
        lookup.update({"worldedit": "FAWE", "train_carts": "TrainCarts"})
        pending = set(focus or CATALOG)
        attempted = set()
        while pending:
            k = min(pending)
            pending.remove(k)
            attempted.add(k)
            jar = jars / (k + ".jar")
            try:
                if k in BRIDGE:
                    f.geyser_plugin(jars, *BRIDGE[k], k, REPORT)
                else:
                    f.PUBLIC[k] = m.select(k)
                    f.modrinth(jars, k, m.MC, REPORT)
                name = m.stack.descriptor_name(jar)
                deps, aliases = dependencies(jar)
                if name.lower() in {v.lower() for v in names.values()}:
                    raise ValueError("Duplicate descriptor")
                with jar.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                if k == "TrainCarts":
                    deps.add("BKCommonLib")
                if k == "JukeboxBedrock" and digest == "4bfde86b2d07e59dbeee1fdce765b112404933bea91fc7230caf7e83e6ed25f1":
                    # Job 163474861045: EventRegistrar is linked at class load.
                    deps.add("Geyser-Spigot")
                if k == "Geyser-Spigot":
                    deps.add("floodgate")
                emit(plugin=k, descriptor=name, sha256=digest, requires=sorted(deps))
                if focus:
                    pending.update(lookup[d.lower()] for d in deps if lookup.get(d.lower()) in CATALOG - attempted)
                names[k], required[k] = name, deps
                for alias in aliases | {name}:
                    providers.setdefault(alias.lower(), set()).add(k)
            except Exception as exc:
                emit(unavailable=k, error=type(exc).__name__,
                     detail="redacted" if f.SENSITIVE.search(str(exc)) else str(exc)[:180])
        edges = {k: set().union(*(providers.get(d.lower(), set()) for d in deps))
                 for k, deps in required.items()}
        missing = {k: sorted(d for d in deps if d.lower() not in providers)
                   for k, deps in required.items()}
        emit(loaded_inputs=len(names), missing_dependencies={k:v for k,v in missing.items() if v},
             unavailable=sorted(attempted - names.keys()))
        if not names or focus - names.keys():
            return 2

        def boot(active, phase):
            emit(phase=phase, count=len(active), active=sorted(active))
            with tempfile.TemporaryDirectory(dir=root) as work:
                server = Path(work)
                shutil.copy(root / "paper.jar", server)
                plugs = server / "plugins"
                plugs.mkdir()
                for k in active:
                    shutil.copy(jars / (k + ".jar"), plugs)
                cross = BRIDGE.keys() <= active
                labels = [names[k] for k in sorted(active) if not cross or k not in BRIDGE]
                f.prepare(server, labels, "Geyser-Spigot" in active)
                path = server / "console.log"
                try:
                    if focus == active == {"Chunky"}:
                        chunky_probe(server, path, labels)
                    elif focus == active == {"VeinMiner", "VeinMinerEnchantment"}:
                        f.run(server, REPORT, path, labels, cross,
                              console_checks=("minecraft:forceload add 0 0",))
                        key = "veinminer_enchantment:veinminer"
                        write = ("minecraft:setblock 0 200 0 chest",
                                 'minecraft:item replace block 0 200 0 container.0 with diamond_pickaxe[enchantments={"' + key + '":1}]')
                        for cycle in ("write", "read"):
                            commands = write if cycle == "write" else ()
                            f.run(server, REPORT, path, labels, cross,
                                  console_checks=commands + ("minecraft:data get block 0 200 0 Items",))
                            lines = path.read_text(errors="replace").splitlines()
                            ok = any("block data" in line and key in line and "diamond_pickaxe" in line for line in lines)
                            emit(vein_cycle=cycle, enchanted_pickaxe=ok)
                            if not ok:
                                for line in lines:
                                    if any(x in line.lower() for x in ("unknown", "enchantments=", "not loaded", "block data", "invalid")) and not f.SENSITIVE.search(line):
                                        f.note(REPORT, line[:240])
                                raise RuntimeError("Missing enchanted pickaxe in chest")
                    else:
                        f.run(server, REPORT, path, labels, cross)
                    if focus and active == {"floodgate", "CraftEngine", "BetterModel"}:
                        # Compare only synthetic outputs locally, never log key material.
                        key = plugs / "floodgate/key.pem"
                        configs = [plugs / name / "config.yml" for name in ("floodgate", "CraftEngine", "BetterModel")]
                        files = [key, *configs]
                        absent = [str(x.relative_to(plugs)) for x in files if not x.is_file() or not x.stat().st_size]
                        if absent:
                            emit(missing_outputs=absent)
                            return False, None
                        initial = [hashlib.sha256(x.read_bytes()).digest() for x in files]
                        path = server / "restart.log"
                        f.run(server, REPORT, path, labels, cross)
                        changed = [str(x.relative_to(plugs)) for x, old in zip(files, initial)
                                   if not x.is_file() or hashlib.sha256(x.read_bytes()).digest() != old]
                        emit(changed_outputs=changed, persistence_checked=len(files))
                        if changed:
                            return False, None
                    if active == {"MiniMOTD"} and focus:
                        # Only edit the generated fixture after a clean stock boot.
                        configs = list(plugs.glob("*/main.conf"))
                        if len(configs) != 1:
                            emit(blocked="MiniMOTD main.conf missing or ambiguous")
                            return False, None
                        cfg = configs[0]
                        marker = "EtherCraftLab2641"
                        updated, count = re.subn(r'(?m)^(\s*line1\s*[:=]\s*)"[^"\n]*"',
                                                 rf'\g<1>"{marker}"', cfg.read_text())
                        if not count:
                            emit(blocked="MiniMOTD line1 format unknown")
                            return False, None
                        cfg.write_text(updated)
                        original = f.java_status
                        def verify_status():
                            reply = original()
                            if marker not in json.dumps(reply.get("description")):
                                emit(blocked="Synthetic MOTD absent from Java status")
                                raise RuntimeError("MOTD mismatch")
                            emit(motd="Java status marker verified")
                            return reply
                        try:
                            f.java_status = verify_status
                            for cycle in (1, 2):
                                path = server / f"motd-{cycle}.log"
                                f.run(server, REPORT, path, labels, cross)
                                if marker not in cfg.read_text():
                                    emit(blocked="MOTD configuration lost")
                                    return False, None
                                emit(motd_restart=cycle, persisted=True)
                        finally:
                            f.java_status = original
                    emit(phase=phase, checks="passed", approval=False)
                    return True, None
                except (RuntimeError, OSError, EOFError, subprocess.TimeoutExpired) as exc:
                    log = path.read_text(errors="replace") if path.exists() else ""
                    for line in log.splitlines():
                        if (f.ERROR.search(line) or f.COMPAT_WARNING.search(line) or
                                re.search(r"Caused by:|Exception:|Unknown dependency|Disabling |\.jar[/~]", line)):
                            if not f.SENSITIVE.search(line) and "://" not in line:
                                f.note(REPORT, "DIAG " + line[:350])
                    startup = log.split("Stopping server")[0]
                    issues = {}
                    for k in active:
                        pattern = re.escape(names[k]) + r"(?:\s|$)"
                        if re.search(r"Disabling\s+" + pattern, startup, re.I):
                            issues[k] = "disabled"
                        elif re.search(r"Error occurred while enabling\s+" + pattern, startup, re.I):
                            issues[k] = "enable-error"
                        elif re.search(r"ERROR\]: \[" + re.escape(names[k]) + r"\]", startup, re.I):
                            issues[k] = "plugin-error"
                        elif f.READY.search(startup) and not re.search(r"Enabling\s+" + pattern, startup, re.I):
                            issues[k] = "missing-marker"
                    emit(review=issues, phase=phase)
                    failed = suspect(log, active)
                    emit(phase=phase, checks="failed", ready=bool(f.READY.search(log)),
                         stopped="Stopping server" in log, error=type(exc).__name__, suspect=failed)
                    return False, failed

        if focus:
            group = closure(focus, edges)
            return 0 if boot(group, "repair")[0] and not any(missing[k] for k in group) else 1
        active = set(names)
        isolated = []
        while active:
            passed, bad = boot(active, "baseline")
            if not bad:
                break
            isolated.append(bad)
            active.remove(bad)
            # Preserve the distinction between an implicated plugin and its consumers.
            consumers = {k for k in active if bad in closure({k}, edges)}
            active -= consumers
            emit(quarantine=bad, dependent_hold=sorted(consumers), remaining=len(active))
        for bad in isolated:
            boot(closure({bad}, edges), "reproduce-" + bad)
        emit(suspects=isolated, remaining=sorted(active), incomplete=len(names) != 108)
        return 0 if active and passed and not isolated and len(names) == 108 else 1


if __name__ == "__main__":
    raise SystemExit(main())
