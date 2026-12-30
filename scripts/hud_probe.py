"""Isolated BetterHud adapter verification. Keep binary and packs local."""
import os
import time
import yaml
from pathlib import Path
import shutil
import zipfile
import quarantine as q

jar, = Path("hud/build/libs").glob("BetterHud-bukkit*.jar")
q.f.scan_jar(jar)
if q.m.stack.descriptor_name(jar) != "BetterHud":
    raise RuntimeError("Unexpected plugin")
run = q.f.run


def download(folder, label, mc, report):
    if label != "BetterHud":
        raise ValueError(label)
    shutil.copyfile(jar, folder / "BetterHud.jar")
    q.emit(experimental=jar.name, source="8f4b11dc4ffb30aeb4fb35632bb6ec1734546d76")


def check(server, report, path, names, cross):
    root = server / "plugins/BetterHud"
    config = root / "config.yml"
    target = root / "ec-reload.zip"

    def commands_for(cycle):
        yield "betterhud help"
        yield "bh help"
        if cycle == 1:
            data = yaml.safe_load(config.read_text())
            if data["build-folder-location"] != "BetterHud/build" or target.exists():
                raise RuntimeError("Unexpected initial pack configuration")
            text = config.read_text()
            if text.count("BetterHud/build") != 1:
                raise RuntimeError("Ambiguous pack destination")
            config.write_text(text.replace("BetterHud/build", "BetterHud/ec-reload"))
            yield "hud reload"
            for _ in range(60):
                if "Reload successful!" in path.read_text(errors="replace"):
                    break
                time.sleep(0.5)
            else:
                raise RuntimeError("Missing successful HUD reload reply")

    for cycle in (1, 2):
        try:
            run(server, report, path, names, cross, console_checks=commands_for(cycle))
        finally:
            lines = path.read_text(errors="replace").splitlines()
            for line in lines:
                if any(k in line.lower() for k in ("betterhud", "unknown command", "v26_r4", "resource pack", "reload")) and not q.f.SENSITIVE.search(line) and "://" not in line:
                    q.f.note(report, line[:260])
        replies = sum("/hud reload [string] - Reload BetterHud." in line for line in lines)
        q.emit(help_replies=replies, cycle=cycle, new_pack=target.is_file())
        if replies != 2 or not target.is_file() or yaml.safe_load(config.read_text())["build-folder-location"] != "BetterHud/ec-reload":
            raise RuntimeError("Missing help output or persisted pack destination")
        packs = [target]
        valid = False
        for pack in packs:
            with zipfile.ZipFile(pack) as z:
                assets = sum(x.startswith("assets/") for x in z.namelist())
                q.emit(pack=pack.name, assets=assets, metadata="pack.mcmeta" in z.namelist())
                if assets and "pack.mcmeta" in z.namelist() and z.testzip() is None:
                    valid = True
        commands = {line.split("EC_HUD_COMMAND ")[-1] for line in lines if "EC_HUD_COMMAND " in line}
        q.emit(registered=sorted(commands))
        if not valid or not {"betterhud", "bh", "hud"} <= commands or any("Unknown command" in line for line in lines):
            raise RuntimeError("Resource pack or command validation failed")
        q.emit(cycle=cycle, pack_integrity=True)
        if cycle == 1:
            # Retain the first synthetic archive outside the server to prove regeneration.
            target.rename(server.parent / "first-reload.zip")


q.m.select = lambda label: ("internal", "v26_R4")
q.f.modrinth = download
q.f.run = check
os.environ["FOCUS"] = "BetterHud"
raise SystemExit(q.main())
