"""Test an external data pack against the unchanged official Rituals plugin."""
from pathlib import Path
import hashlib
import json
import os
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
    with (server / "server.properties").open("a") as props:
        props.write("initial-enabled-packs=vanilla,file/rituals.zip,file/zz-ec-rituals\n")
    q.emit(stock_pack=hashlib.sha256(stock.read_bytes()).hexdigest(), advancement_source=REV)


def check(server, report, path, labels, cross):
    for n in (1, 2):
        try:
            original_run(server, report, path, labels, cross)
        finally:
            log = path.read_text(errors="replace")
            for line in log.splitlines():
                if ("rituals" in line.lower() or "advancements" in line or "data pack" in line.lower()) and not q.f.SENSITIVE.search(line) and "://" not in line:
                    q.f.note(report, line[:300])
        if "Failed to load function" in log:
            raise RuntimeError("Function loading failed")
        q.emit(clean_cycle=n)


if __name__ == "__main__":
    original_prepare, original_run = q.f.prepare, q.f.run
    q.f.prepare, q.f.run = prepare, check
    os.environ["FOCUS"] = "TotemRituals"
    raise SystemExit(q.main())
