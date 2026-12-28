"""Expanded synthetic fixture; never takes production configurations or data."""
from __future__ import annotations
import hashlib, importlib.util, io, os, re, sys, tempfile, zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("fixture", Path(__file__).with_name("plugin-compat.py"))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
# Exact public versions identified from the upstream catalogs. Slugs are
# resolved via upstream API and project identity independently checked.
EXTRA = {
    "FAWE": ("fastasyncworldedit", "lmHhJ4ZF"),
    "WorldGuard": ("worldguard", "fiHLM6oY"),
    "PlaceholderAPI": ("placeholderapi", "pIvQcXW8"),
    "BedrockGUI": ("bedrockgui", "1Tn4voJu"),
    "BetterBedrockMenus": ("better-bedrock-menus", "xIhCeUq6"),
    "SkBee": ("skbee", "FUHfTDWo"),
    "skript-luckperms": ("skript-luckperms", "G4E37FMz"),
    "Accessory": ("accessory-plus", "p727KwYn"),
}
PROFILES = {
    "baseline": (273, "m78nFxYg"),
    "paper-only": (278, "m78nFxYg"),
    "packet-update": (278, "qayhOCO2"),
}
IOC = re.compile(rb"com[./]thiccindustries[./]debugger", re.I)
MAX_NESTED = 1 << 28
original_scan = base.scan_jar

def strict_scan(path):
    original_scan(path)
    entries = 0
    expanded = 0
    def visit(archive, depth=0):
        nonlocal entries, expanded
        for info in archive.infolist():
            entries += 1
            expanded += info.file_size
            if entries > 350_000 or expanded > 1_500_000_000:
                raise RuntimeError("Static scan limit exceeded")
            name = info.filename.replace("\\", "/")
            if base.UNSAFE_COMPONENT.search(name):
                raise RuntimeError("Known malicious namespace found")
            if info.is_dir():
                continue
            if name.lower().endswith(".class"):
                if info.file_size > 10_000_000 or IOC.search(archive.read(info)):
                    raise RuntimeError("Class rejected by IOC/size screening")
            elif name.lower().endswith((".jar", ".zip")):
                if depth >= 3 or info.file_size > MAX_NESTED:
                    raise RuntimeError("Nested archive exceeds static scan limits")
                with zipfile.ZipFile(io.BytesIO(archive.read(info))) as nested:
                    visit(nested, depth + 1)
    with zipfile.ZipFile(path) as archive:
        visit(archive)

def descriptor_name(path):
    with zipfile.ZipFile(path) as z:
        for p in ("paper-plugin.yml", "plugin.yml"):
            if p not in z.namelist():
                continue
            val = z.read(p).decode("utf-8-sig")
            m = re.search(r"^name:\s*['\"]?([A-Za-z0-9_.-]+)", val, re.M)
            if m:
                return m.group(1)
    raise RuntimeError("Plugin descriptor name not found")

def main():
    os.umask(0o077)
    profile = sys.argv[1]
    paper, packet = PROFILES[profile]
    out = Path("test-output").resolve()
    out.mkdir(exist_ok=True)
    report = out / "compat-report.txt"
    log = out / "compat-console.log"
    report.write_text(f"Expanded isolated public fixture: {profile}. Not a production replica.\n")
    base.scan_jar = strict_scan
    try:
        with tempfile.TemporaryDirectory(prefix="ethercraft-stable-fixture-") as tmp:
            server = Path(tmp)
            plugs = server / "plugins"
            plugs.mkdir()
            base.paper(server, "26.3", paper, report)
            base.PUBLIC["packetevents"] = ("HYKaKraK", packet)
            for name, (slug, ver) in EXTRA.items():
                p = base.api(f"https://api.modrinth.com/v2/project/{slug}", "api.modrinth.com")
                if p.get("slug") != slug:
                    raise RuntimeError("Unexpected project slug")
                base.PUBLIC[name] = (p["id"], ver)
            for name in base.PUBLIC:
                base.modrinth(plugs, name, "26.3", report)
            base.geyser_plugin(plugs, "geyser", "2.13.0-SNAPSHOT", 1358, "Geyser-Spigot", report)
            base.geyser_plugin(plugs, "floodgate", "2.2.5-SNAPSHOT", 143, "floodgate", report)
            # Source checkout at pinned public commit, separately built in this
            # runner. No downloaded historical or production binaries.
            own = list(Path("race-source/target").glob("EtherRaceSystem-0.2.1.jar"))
            if len(own) != 1:
                raise RuntimeError("Expected one newly built EtherRaceSystem JAR")
            strict_scan(own[0])
            dest = plugs / "EtherRaceSystem.jar"
            dest.write_bytes(own[0].read_bytes())
            base.note(report, "EtherRaceSystem public pinned source, SHA-256=" + hashlib.sha256(dest.read_bytes()).hexdigest())
            names = []
            for p in plugs.glob("*.jar"):
                n = descriptor_name(p)
                base.note(report, f"Descriptor: {p.name}: {n}")
                if n.lower() not in ("geyser-spigot", "floodgate"):
                    names.append(n)
            if len(names) != len(set(n.lower() for n in names)):
                raise RuntimeError("Duplicate plugin names")
            base.prepare(server, names, True)
            base.run(server, report, log, names, True)
        return 0
    except Exception as e:
        base.note(report, "FAIL: " + type(e).__name__ + ": " + (str(e) if not base.SENSITIVE.search(str(e)) else "[redacted]"))
        return 1
    finally:
        if log.exists():
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
            keep = [line for line in lines if re.search(r"\b(?:ERROR|WARN|FATAL)\]:|Exception|Enabling |Disabling |Done \(|TESTLAB-SKRIPT-OK", line, re.I) and not base.SENSITIVE.search(line)]
            (out / "compat-diagnostics.txt").write_text("\n".join(keep[-300:]) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
