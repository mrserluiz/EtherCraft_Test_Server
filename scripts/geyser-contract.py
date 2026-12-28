"""Static public Geyser/Cloudburst API contract inspection. No JAR is executed."""
import importlib.util, os, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
spec=importlib.util.spec_from_file_location("stack",Path(__file__).with_name("stable-stack.py"))
stack=importlib.util.module_from_spec(spec);spec.loader.exec_module(stack)
base=stack.base;base.scan_jar=stack.strict_scan
out=Path("test-output").resolve();out.mkdir(exist_ok=True)
report=out/"geyser-contract.txt";report.write_text("Official public crossplay API signatures, no plugin runtime or production data.\n")
CONTRACT={
 "org.geysermc.geyser.GeyserImpl":[r" getInstance\(\)",r" connectionByUuid\(java\.util\.UUID\)"],
 "org.geysermc.geyser.session.GeyserSession":[r" getOpenInventory\(\)",r" getUpstream\(\)",r" getItemMappings\(\)"],
 "org.geysermc.geyser.session.UpstreamSession":[r" getSession\(\)"],
 "org.geysermc.geyser.registry.type.ItemMappings":[r" getDefinition\(java\.lang\.String\)"],
 "org.geysermc.geyser.inventory.AnvilContainer":[],
 "org.cloudburstmc.protocol.bedrock.BedrockSession":[r" getPeer\(\)"],
 "org.cloudburstmc.protocol.bedrock.BedrockPeer":[r" getChannel\(\)"],
 "org.cloudburstmc.protocol.bedrock.netty.BedrockPacketWrapper":[r" getPacket\(\)"],
 "org.cloudburstmc.protocol.bedrock.packet.InventorySlotPacket":[r"int getContainerId\(\)",r"int getSlot\(\)",r" getItem\(\)",r" setItem\(org\.cloudburstmc\.protocol\.bedrock\.data\.inventory\.ItemData\)"],
 "org.cloudburstmc.protocol.bedrock.data.inventory.ContainerId":[r"int UI = 124;"],
 "org.cloudburstmc.protocol.bedrock.data.inventory.ItemData":[r" getDefinition\(\)",r" toBuilder\(\)",r" getNetId\(\)"],
 "org.cloudburstmc.protocol.bedrock.data.inventory.ItemData$Builder":[r" definition\(org\.cloudburstmc\.protocol\.bedrock\.data\.definitions\.ItemDefinition\)",r" build\(\)"],
 "org.cloudburstmc.protocol.bedrock.data.definitions.ItemDefinition":[r" getIdentifier\(\)"],
}
def note(m):base.note(report,m)
build=int(sys.argv[1]);version={1344:"2.12.2-SNAPSHOT",1358:"2.13.0-SNAPSHOT"}[build]
try:
    with tempfile.TemporaryDirectory(prefix="geyser-static-") as d:
        root=Path(d);base.geyser_plugin(root,"geyser",version,build,"Geyser",report)
        jar=root/"Geyser.jar"
        env={k:os.environ[k] for k in ("PATH","JAVA_HOME","LANG","LC_ALL","TZ") if k in os.environ}
        cache={}
        def api(name,depth=0):
            if name in cache:return cache[name]
            if depth>8:return ""
            p=subprocess.run(["javap","-classpath",str(jar),"-public","-constants",name],text=True,capture_output=True,env=env,timeout=30)
            if p.returncode!=0:return ""
            s=p.stdout;cache[name]=s
            header=next((ln for ln in s.splitlines() if ln.startswith("public ") and (" class " in ln or " interface " in ln)), "")
            # javap lists declared methods; inspect supported parent/interfaces
            # so an inherited public accessor isn't mislabeled as removed.
            rest=re.split(r"\b(?:extends|implements)\b",header,maxsplit=1)
            if len(rest)==2:
                for parent in re.findall(r"(?:org\.geysermc|org\.cloudburstmc|io\.netty)\.[\w.$]+",rest[1]):
                    if parent!=name:s+="\n"+api(parent,depth+1)
            cache[name]=s;return s
        missing=[]
        for cl,methods in CONTRACT.items():
            s=api(cl)
            if not s:missing.append(cl+" class unresolved");continue
            for needle in methods:
                if not re.search(needle,s):missing.append(cl+" / "+needle)
            note("Inspected "+cl)
        for m in missing:note("UNRESOLVED: "+m)
        if missing:raise RuntimeError("Public bytecode contract has unresolved members; inspect before runtime use")
        note("PASS: all selected public signatures and UI constant found; no packet hook, item mapping, anvil transaction or client tested.")
except Exception as e:
    note("FAIL: "+type(e).__name__+": "+(str(e) if not base.SENSITIVE.search(str(e)) else "[redacted]"))
    sys.exit(1)
