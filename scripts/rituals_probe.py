"""Test an external data pack against the unchanged official Rituals plugin."""
from pathlib import Path
import hashlib
import json
import os
import time
import zipfile
import quarantine as q

REV = "0cb63cc56c37f5f199f3a3e58557e4e68973887c"
ADV = "data/rituals/advancement/guide/place_totem.json"
WARN = "data/rituals/function/totem/warn_ritual_locked.mcfunction"


def prepare(server, labels, cross):
    original_prepare(server, labels, cross)
    jar = server / "plugins/TotemRituals.jar"
    if hashlib.sha256(jar.read_bytes()).hexdigest() != "8ad02d9e4cbf02e57dfb151d21aa0a70e609658f1fd786c37b84be559119c738":
        raise RuntimeError("Unexpected Rituals version")
    packs = server / "synthetic-world/datapacks"
    packs.mkdir(parents=True, exist_ok=True)
    stock = packs / "rituals.zip"
    with zipfile.ZipFile(jar) as z:
        stock.write_bytes(z.read("rituals-datapack.zip"))
    with zipfile.ZipFile(stock) as z:
        if ADV in z.namelist():
            raise RuntimeError("Recheck upstream advancement")
        text = z.read(WARN)
        meta = json.loads(z.read("pack.mcmeta"))
    old = b'block_state:{Name:"minecraft:barrier"}'
    if text.count(old) != 1:
        raise RuntimeError("Expected one legacy particle")
    overlay = packs / "zz-ec-rituals"
    for resource in (ADV, WARN):
        (overlay / resource).parent.mkdir(parents=True, exist_ok=True)
    meta["pack"]["description"] = "TestLab Rituals compatibility"
    (overlay / "pack.mcmeta").write_text(json.dumps(meta))
    (overlay / WARN).write_bytes(text.replace(old, old.replace(b"Name:", b"id:")))
    q.f.download("https://raw.githubusercontent.com/Underwood-Inc/rituals/" + REV + "/" + ADV,
                 {"raw.githubusercontent.com"}, "884ced7165ed97cd0297c7b8b576c6d349f271d44e02c1ab4762371b7f1fae8d",
                 "sha256", overlay / ADV)
    # Parsing this function requires the historical advancement to resolve.
    probe = overlay / "data/ec_lab/function/check.mcfunction"
    probe.parent.mkdir(parents=True)
    probe.write_text(
        "advancement grant @a only rituals:guide/place_totem\n"
        "execute if block ~ ~ ~ minecraft:barrier "
        "if entity @e[type=minecraft:interaction,tag=rituals.totem,tag=!rituals.new_totem,tag=ec.fixture,"
        "distance=..1,scores={rituals.tier=1,rituals.id=1..}] run say EC_RITUALS_VALID\n"
    )
    with (server / "server.properties").open("a") as props:
        props.write("initial-enabled-packs=vanilla,file/rituals.zip,file/zz-ec-rituals\n")
    q.emit(stock_pack=hashlib.sha256(stock.read_bytes()).hexdigest(), advancement_source=REV)


def commands(n):
    yield "minecraft:forceload add 0 0"
    time.sleep(3)
    at = "minecraft:execute in minecraft:overworld positioned 0 310 0 "
    if n == 1:
        yield at + "if block ~ ~ ~ air if block ~ ~1 ~ air run function rituals:totem/place_at_target"
        # Explicitly separate the entity initializer from player-dependent summoning.
        yield at + "if block ~ ~ ~ barrier unless entity @e[type=interaction,distance=..1] run summon interaction ~ ~ ~ {Tags:[\"rituals.totem\",\"rituals.new_totem\",\"ec.fixture\"],height:2.5f,width:1.0f,response:1b}"
        yield at + "as @e[type=interaction,tag=ec.fixture,distance=..1] at @s run function rituals:totem/initialize"
    time.sleep(1)
    for condition in ("block ~ ~ ~ barrier", "block ~ ~1 ~ barrier", "entity @e[type=interaction,distance=..2]", "entity @e[tag=rituals.totem,distance=..2]", "entity @e[tag=rituals.totem,scores={rituals.tier=1},distance=..2]", "entity @e[tag=rituals.totem,scores={rituals.id=1..},distance=..2]"):
        yield at + "if " + condition + " run say EC_CHECK " + condition
    yield at + "as @e[type=interaction,tag=rituals.totem,distance=..1,limit=1] at @s run function rituals:totem/warn_ritual_locked {interacting_uuid:[I;0,0,0,1]}"
    yield at + "run function ec_lab:check"


def check(server, report, path, labels, cross):
    for n in (1, 2):
        try:
            original_run(server, report, path, labels, cross, console_checks=commands(n))
        finally:
            log = path.read_text(errors="replace")
            for line in log.splitlines():
                if ("EC_CHECK" in line or "System chat:" in line or "ec_lab" in line or "rituals" in line.lower() or "advancements" in line or "data pack" in line.lower()) and not q.f.SENSITIVE.search(line) and "://" not in line:
                    q.f.note(report, line[:300])
        if not any("EC_RITUALS_VALID" in line and "INFO]:" in line for line in log.splitlines()):
            raise RuntimeError("Totem state not confirmed")
        if "Failed to load function" in log:
            raise RuntimeError("Function loading failed")
        q.emit(clean_cycle=n, synthetic_entity_initialized=True, player_placement_verified=False)


if __name__ == "__main__":
    original_prepare, original_run = q.f.prepare, q.f.run
    q.f.prepare, q.f.run = prepare, check
    os.environ["FOCUS"] = "TotemRituals"
    raise SystemExit(q.main())
