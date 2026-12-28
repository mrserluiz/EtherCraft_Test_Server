"""Official binaries only, ephemeral offline accounts, loopback-only network."""
from __future__ import annotations
import hashlib, importlib.util, json, os, subprocess, sys, tempfile, uuid
from pathlib import Path
spec = importlib.util.spec_from_file_location("stack", Path(__file__).with_name("stable-stack.py"))
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)
base = stack.base

def offline_uuid(name):
    return str(uuid.UUID(bytes=hashlib.md5(("OfflinePlayer:" + name).encode()).digest(), version=3))

def main():
    os.umask(0o077)
    build = int(sys.argv[1])
    kind = sys.argv[2]
    out = Path("test-output").resolve()
    out.mkdir(exist_ok=True)
    report = out / "compat-report.txt"
    report.write_text(f"Gameplay fixture Paper 26.3 #{build}, {kind}. Synthetic offline accounts; NOT production authentication.\n")
    base.scan_jar = stack.strict_scan
    try:
        with tempfile.TemporaryDirectory(prefix="ethercraft-gameplay-") as tmp:
            server = Path(tmp)
            plugins = server / "plugins"
            plugins.mkdir()
            base.paper(server, "26.3", build, report)
            base.PUBLIC["packetevents"] = ("HYKaKraK", "m78nFxYg")
            base.PUBLIC["ViaBackwards"] = ("NpvuJQoq", "dEwi3U1a")
            names = tuple(base.PUBLIC)
            for name in names:
                base.modrinth(plugins, name, "26.3", report)
            base.geyser_plugin(plugins, "geyser", "2.13.0-SNAPSHOT", 1358, "Geyser-Spigot", report)
            base.geyser_plugin(plugins, "floodgate", "2.2.5-SNAPSHOT", 143, "floodgate", report)
            base.prepare(server, names, True)
            # This offline authentication setting exists ONLY in a disposable
            # localhost server. No external signalling or real accounts.
            prop = server / "server.properties"
            prop.write_text(prop.read_text().replace("online-mode=true", "online-mode=false") +
                            "enforce-secure-profile=false\nallow-flight=true\n")
            accounts = ["LabOwner", "LabVisitor", "LabBedrock"]
            (server / "whitelist.json").write_text(json.dumps([{"uuid": offline_uuid(n), "name": n} for n in accounts]))
            cfg = server / "plugins/GriefPreventionData/config.yml"
            cfg.write_text(cfg.read_text() + "    InitialBlocks: 1000\n")
            geyser = server / "plugins/Geyser-Spigot/config.yml"
            geyser.write_text(geyser.read_text().replace("transport: nethernet", "transport: both").replace("webrtc-port: 0", "webrtc-port: 19133").replace("auth-type: floodgate", "auth-type: offline"))
            script = Path(__file__).with_name("gameplay-clients.cjs").resolve()
            env = {k: os.environ[k] for k in ("PATH", "JAVA_HOME", "LANG", "LC_ALL", "TZ", "NODE_PATH") if k in os.environ}
            env["HOME"] = str(server)
            result = subprocess.run(["node", str(script), str(server), kind, str(report), str(out / "gameplay-diagnostics.txt")], env=env, timeout=560)
            return result.returncode
    except Exception as e:
        base.note(report, "FAIL: " + type(e).__name__ + ": " + (str(e) if not base.SENSITIVE.search(str(e)) else "[redacted]"))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
