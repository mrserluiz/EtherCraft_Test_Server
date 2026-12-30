"""Disposable public-plugin compatibility fixture. No production data or secrets."""
from __future__ import annotations
import hashlib
import json
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urlparse

UA = "EtherCraft-TestLab/0.3 (https://github.com/mrserluiz/EtherCraft_Test_Server)"
# Each version is an exact public upstream release ID, reviewed for the intended fixture.
# Project IDs are checked against the version response, not inferred from a filename.
PUBLIC = {
    "GriefPrevention": ("O4o4mKaq", "MtwPHMAS"),
    "LuckPerms": ("Vebnzrzj", "kDV5uNjT"),
    "CraftEngine": ("tRX6FMfQ", "BhXprWvD"),
    "packetevents": ("HYKaKraK", "qayhOCO2"),
    "Skript": ("xFNYAvMk", "md6XoYzV"),
    "ViaVersion": ("P1OZGk5p", "kKCCUxhD"),
}
PROFILES = {
    "stable-public-stack": ("26.3", 278, ("GriefPrevention", "LuckPerms", "CraftEngine", "packetevents", "Skript", "ViaVersion"), True),
    "experimental-public-stack": ("26.4.1", 91, ("GriefPrevention", "LuckPerms", "CraftEngine", "packetevents", "ViaVersion"), True),
    "experimental-legacy-skript": ("26.4.1", 91, ("Skript",), False),
}
READY = re.compile(r"\bDone \([0-9.,]+s\)! For help")
ERROR = re.compile(r"\b(?:ERROR|FATAL)\]:|Exception in server tick loop|Failed to start the minecraft server", re.I)
COMPAT_WARNING = re.compile(r"Failed to register Brigadier commands|Failed to initialize Brigadier support|ViaVersion does not have any compatible versions for this server version", re.I)
SENSITIVE = re.compile(r"password|token|credential|secret|private.key|authorization|api.key|bearer|device.code", re.I)
UNSAFE_COMPONENT = re.compile(r"(?:^|/)com/thiccindustries/debugger(?:/|$)", re.I)
REPO = "https://github.com/mrserluiz/EtherCraft_Test_Server"

class StrictRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, allowed):
        self.allowed = allowed
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        allow_url(newurl, self.allowed)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def allow_url(url, hosts):
    p = urlparse(url)
    if p.scheme != "https" or p.hostname not in hosts or p.username or p.password or p.port not in (None, 443):
        raise ValueError("URL outside trusted upstream allowlist")

def request(url, hosts):
    allow_url(url, hosts)
    op = urllib.request.build_opener(StrictRedirect(hosts))
    response = op.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90)
    allow_url(response.geturl(), hosts)
    return response

def api(url, host):
    with request(url, {host}) as f:
        return json.load(f)

def scan_jar(path):
    # IOC screen only; passing does not prove safety.
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) > 150000 or any(UNSAFE_COMPONENT.search(n.replace("\\", "/")) for n in names):
            raise RuntimeError("JAR rejected by static IOC screen")
        if not any(n in names for n in ("plugin.yml", "paper-plugin.yml")):
            raise RuntimeError("JAR has no Bukkit/Paper descriptor")

def download(url, hosts, expected, algorithm, dest, plugin=False):
    h = hashlib.new(algorithm)
    if not re.fullmatch("[0-9a-fA-F]{%d}" % (h.digest_size * 2), expected):
        raise RuntimeError("Invalid upstream checksum")
    try:
        with request(url, hosts) as src, dest.open("xb") as out:
            total = 0
            while chunk := src.read(65536):
                total += len(chunk)
                if total > 200 * 1024 * 1024:
                    raise RuntimeError("Unexpectedly large download")
                h.update(chunk)
                out.write(chunk)
        if h.hexdigest() != expected.lower():
            raise RuntimeError("Upstream checksum mismatch")
        if plugin:
            scan_jar(dest)
    except Exception:
        dest.unlink(missing_ok=True)
        raise

def note(report, message):
    print(message, flush=True)
    with report.open("a", encoding="utf-8") as f:
        f.write(message + "\n")

def paper(server, mc, number, report):
    builds = api(f"https://fill.papermc.io/v3/projects/paper/versions/{mc}/builds", "fill.papermc.io")
    matches = [b for b in builds if b["id"] == number]
    if len(matches) != 1:
        raise RuntimeError("Paper build not uniquely found")
    build = matches[0]
    dl = build["downloads"]["server:default"]
    sha = dl["checksums"]["sha256"]
    download(dl["url"], {"fill-data.papermc.io", "fill.papermc.io"}, sha, "sha256", server / "paper.jar")
    note(report, f"Paper {mc} #{number}, channel={build['channel']}, SHA-256={sha}")
    if mc == "26.3" and build["channel"].casefold() != "stable":
        raise RuntimeError("Stable reference is not on stable channel")

def modrinth(plugins, name, mc, report):
    project, ver = PUBLIC[name]
    info = api(f"https://api.modrinth.com/v2/version/{ver}", "api.modrinth.com")
    if info["id"] != ver or (project and info["project_id"] != project):
        raise RuntimeError("Version identity mismatch")
    if not set(info["loaders"]) & {"paper", "spigot", "bukkit"}:
        raise RuntimeError("Not a Bukkit/Paper artifact")
    primary = [f for f in info["files"] if f.get("primary") and f["filename"].lower().endswith(".jar")]
    if len(primary) != 1:
        raise RuntimeError("Expected exactly one primary JAR")
    f = primary[0]
    sha = f["hashes"]["sha512"]
    base = ".".join(mc.split(".")[:2])
    declared = sorted(x for x in info["game_versions"] if x == mc or x == base or x.startswith(base + "."))
    required = [d for d in info.get("dependencies", []) if d.get("dependency_type") == "required"]
    note(report, f"{name} {info['version_number']}: target advertised={bool(declared)}, required metadata deps={len(required)}, id={ver}, SHA-512={sha}")
    download(f["url"], {"cdn.modrinth.com"}, sha, "sha512", plugins / f"{name}.jar", True)

def geyser_plugin(plugins, project, version, build, name, report):
    root = f"https://download.geysermc.org/v2/projects/{project}"
    variants = api(root, "download.geysermc.org").get("versions", [])
    for candidate in dict.fromkeys([version, "latest", *[v for v in variants[-6:] if isinstance(v, str)]]):
        root_build = f"{root}/versions/{candidate}/builds/{build}"
        try:
            data = api(root_build, "download.geysermc.org")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            raise
        if data.get("build") != build:
            continue
        sha = data["downloads"]["spigot"]["sha256"]
        download(root_build + "/downloads/spigot", {"download.geysermc.org"}, sha, "sha256", plugins / f"{name}.jar", True)
        note(report, f"{name} {candidate} build #{build}, SHA-256={sha}")
        return
    raise RuntimeError("Official GeyserMC build not found")

def varint(n):
    n &= 0xffffffff
    out = bytearray()
    while n >= 128:
        out.append((n & 127) | 128)
        n >>= 7
    out.append(n)
    return bytes(out)

def framed(payload):
    return varint(len(payload)) + payload

def read_varint(stream):
    n = 0
    for i in range(5):
        b = stream.read(1)
        if not b:
            raise EOFError("Unexpected EOF")
        n |= (b[0] & 127) << (i * 7)
        if not b[0] & 128:
            return n
    raise ValueError("Malformed varint")

def java_status():
    host = b"127.0.0.1"
    handshake = varint(0) + varint(-1) + varint(len(host)) + host + struct.pack(">H", 25565) + varint(1)
    with socket.create_connection(("127.0.0.1", 25565), 5) as s:
        s.settimeout(5)
        s.sendall(framed(handshake) + framed(varint(0)))
        f = s.makefile("rb")
        length = read_varint(f)
        if not 1 <= length <= 262144 or read_varint(f) != 0:
            raise RuntimeError("Invalid server status reply")
        size = read_varint(f)
        if not 1 <= size <= length:
            raise RuntimeError("Invalid JSON length")
        return json.loads(f.read(size))

def prepare(server, names, crossplay):
    (server / "eula.txt").write_text("eula=true\n")
    (server / "server.properties").write_text(
        "online-mode=true\nwhite-list=true\nenforce-whitelist=true\nserver-ip=127.0.0.1\n"
        "server-port=25565\nmax-players=2\nlevel-name=synthetic-world\nview-distance=3\n"
        "simulation-distance=3\nlevel-type=minecraft:normal\nspawn-protection=0\n"
        "enable-rcon=false\nenable-query=false\nmotd=Isolated compatibility fixture\n"
    )
    (server / "whitelist.json").write_text("[]\n")
    (server / "ops.json").write_text("[]\n")
    if "GriefPrevention" in names:
        cfg = server / "plugins/GriefPreventionData/config.yml"
        cfg.parent.mkdir()
        cfg.write_text("GriefPrevention:\n  Claims:\n    Mode:\n      synthetic-world: Survival\n    LockWoodenDoors: true\n    LockTrapDoors: true\n    LockFenceGates: true\n")
    if "Skript" in names:
        d = server / "plugins/Skript/scripts"
        d.mkdir(parents=True)
        (d / "testlab-probe.sk").write_text(
            'command /testlabprobe:\n    executable by: console\n    trigger:\n        send "TESTLAB-SKRIPT-OK" to console\n'
        )
    if crossplay:
        d = server / "plugins/Geyser-Spigot"
        d.mkdir()
        (d / "config.yml").write_text(
            "config-version: 12\nbedrock:\n  address: 127.0.0.1\n  port: 19132\n"
            "  transport: nethernet\n  webrtc-port: 0\n  clone-remote-port: false\n"
            "  signaling:\n    mode: builtin\n    stun-discovery: false\n    advertise-addresses: []\n"
            "java:\n  auth-type: floodgate\nlog-player-ip-addresses: false\nsaved-user-logins: []\ndebug-mode: false\n"
        )

def check_output(log, names, crossplay):
    problems = []
    for n in names:
        # Startup marker must exist; no disable marker ahead of normal shutdown.
        if not re.search(r"Enabling\s+" + re.escape(n) + r"(?:\s+v|\s+|$)", log, re.I):
            problems.append(f"no enable marker: {n}")
        if re.search(r"Disabling\s+" + re.escape(n) + r"(?:\s+v|\s+|$)", log, re.I):
            problems.append(f"disabled before normal shutdown: {n}")
    if crossplay and not re.search(r"\[Geyser-Spigot\].*Done \([0-9.,]+s\)!", log, re.I):
        problems.append("Geyser did not report ready")
    if ERROR.search(log):
        problems.append("ERROR/FATAL in startup log")
    if COMPAT_WARNING.search(log):
        problems.append("explicit component compatibility warning in startup log")
    return problems

def run(server, report, logpath, names, crossplay, *, console_checks=()):
    names = tuple(names) + (("Geyser-Spigot", "floodgate") if crossplay else ())
    # No GitHub tokens or tunnel credentials reach plugin subprocesses.
    env = {k: os.environ[k] for k in ("PATH", "JAVA_HOME", "LANG", "LC_ALL", "TZ") if k in os.environ}
    env["HOME"] = str(server)
    with logpath.open("wb") as output:
        proc = subprocess.Popen(["java", "-Xms512M", "-Xmx3G", "-jar", "paper.jar", "--nogui"], cwd=server,
                                stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT, text=True, env=env)
        try:
            def log():
                return logpath.read_text(encoding="utf-8", errors="replace")
            def command(s):
                proc.stdin.write(s + "\n")
                proc.stdin.flush()
            deadline = time.monotonic() + 340
            while time.monotonic() < deadline and proc.poll() is None and not READY.search(log()):
                time.sleep(1)
            if proc.poll() is not None or not READY.search(log()):
                raise RuntimeError("Paper did not become ready")
            # Give plugins' deferred startup work a bounded opportunity to complete.
            time.sleep(12)
            status = java_status()
            if status.get("players", {}).get("online") != 0:
                raise RuntimeError("Unexpected client connected to private fixture")
            note(report, "Java localhost status: PASS (not a login/gameplay test)")
            for n in names:
                command("version " + n)
            if "Skript" in names:
                command("testlabprobe")
            for probe in console_checks:
                command(probe)
            command("plugins")
            time.sleep(4)
            started = log()
            problems = check_output(started, names, crossplay)
            if "Skript" in names and "TESTLAB-SKRIPT-OK" not in started:
                problems.append("synthetic Skript console command failed")
            if "GriefPrevention" in names:
                cfg = (server / "plugins/GriefPreventionData/config.yml").read_text()
                if not all(re.search(r"^\s+" + k + r": true\s*$", cfg, re.M) for k in ("LockWoodenDoors", "LockTrapDoors", "LockFenceGates")):
                    problems.append("synthetic GriefPrevention setting persistence failed")
                else:
                    note(report, "GriefPrevention synthetic config persistence: PASS (not claim access gameplay)")
            for item in problems:
                note(report, "FAIL: " + item)
            command("stop")
            code = proc.wait(timeout=90)
            stopped = log()
            if code != 0 or "Stopping server" not in stopped:
                problems.append("unclean server shutdown")
            if ERROR.search(stopped):
                problems.append("ERROR/FATAL in complete log")
            if COMPAT_WARNING.search(stopped) and not COMPAT_WARNING.search(started):
                problems.append("explicit component compatibility warning during shutdown")
            if problems:
                raise RuntimeError("One or more fixture checks failed")
            note(report, "PASS: public fixture startup, registered enable markers, local Java status, clean stop.")
            if crossplay:
                note(report, "Geyser startup checked; Bedrock login/gameplay NOT tested.")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)

def main():
    os.umask(0o077)
    profile = sys.argv[1]
    mc, build, names, crossplay = PROFILES[profile]
    out = Path("test-output").resolve()
    out.mkdir(exist_ok=True)
    report, logpath = out / "compat-report.txt", out / "compat-console.log"
    report.write_text(f"Public fixture {profile}. NOT a production replica or deployment approval.\n")
    try:
        with tempfile.TemporaryDirectory(prefix="ethercraft-fixture-") as d:
            server = Path(d)
            plugins = server / "plugins"
            plugins.mkdir()
            paper(server, mc, build, report)
            for name in names:
                modrinth(plugins, name, mc, report)
            if crossplay:
                geyser_plugin(plugins, "geyser", "2.13.0-SNAPSHOT", 1358, "Geyser-Spigot", report)
                geyser_plugin(plugins, "floodgate", "2.2.5-SNAPSHOT", 143, "floodgate", report)
            prepare(server, names, crossplay)
            run(server, report, logpath, names, crossplay)
        return 0
    except Exception as e:
        note(report, "FAIL: " + type(e).__name__ + ": " + (str(e) if not SENSITIVE.search(str(e)) else "[redacted]"))
        return 1
    finally:
        if logpath.exists():
            lines = logpath.read_text(encoding="utf-8", errors="replace").splitlines()
            # Only synthetic diagnostic excerpts, never files, keys or full server configuration.
            keep = [line for line in lines if re.search(r"\b(?:ERROR|WARN|FATAL)\]:|Exception|Enabling |Disabling |Done \(|TESTLAB-SKRIPT-OK", line, re.I) and not SENSITIVE.search(line)]
            (out / "compat-diagnostics.txt").write_text("\n".join(keep[-250:]) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
