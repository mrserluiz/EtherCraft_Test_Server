"""Public, disposable compatibility matrix. No production configuration or data."""
from __future__ import annotations
import importlib.util, json, os, re, sys, tempfile
from pathlib import Path
from urllib.parse import quote

spec=importlib.util.spec_from_file_location("stack",Path(__file__).with_name("stable-stack.py"))
stack=importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)
f=stack.base
f.scan_jar=stack.strict_scan
# Exact upstream labels, not a dynamically chosen "latest"; aliases only for synthetic filenames.
CANDIDATES={
 "ViaVersion":("viaversion","5.13.3-SNAPSHOT+1185","1pHnnvih"),
 "CraftEngine":("craftengine","26.12.1","BhXprWvD"),
 "packetevents":("packetevents","2.15.1+spigot","qayhOCO2"),
 "GriefPrevention":("griefprevention","16.18.8","MtwPHMAS"),
 "LuckPerms":("luckperms","v5.5.95-bukkit","kDV5uNjT"),
 "Skript":("skript","2.17.2",None),
 "WorldGuard":("worldguard","7.0.22",None),
 "FAWE":("fastasyncworldedit","2.16.3","lmHhJ4ZF"),
 "PlaceholderAPI":("placeholderapi","2.12.3","pIvQcXW8"),
 "Multiverse-Core":("multiverse-core","5.9.0",None),
 "Multiverse-Inventories":("multiverse-inventories","5.3.7",None),
 "Multiverse-Portals":("multiverse-portals","5.3.0",None),
 "AuthMe":("authmereloaded","6.1.0",None),
 "SkinsRestorer":("skinsrestorer","15.12.7",None),
 "BedrockSkinRestorer":("bedrock-skin-restorer","2.0.0",None),
 "NBTAPI":("nbtapi","2.16.2",None),
 "Chunky":("chunky","1.5.123",None),
 "ArenaRegen":("arenaregen","4.0.1",None),
 "BetterStructures":("betterstructures","2.7.19",None),
 "EliteMobs":("elitemobs","10.9.34",None),
 "BetterModel":("bettermodel","3.10.0-SNAPSHOT-566",None),
 "FreeMinecraftModels":("free-minecraft-models","2.21.0",None),
 "NPCPlugin":("npc-plugin","3.7.1",None),
 "SuperEnchants":("superenchants","5.0.2",None),
 "Theosis":("theosis","1.5",None),
 "CrazyEnchantments":("crazyenchantments","26.3-b3d45a2","QFgPeo62"),
 "CustomCrafting":("customcrafting","5.0-alpha.6+paper",None),
 "Scafall":("scafall","1.0-alpha.4.0+paper",None),
 "CommandAPI":("commandapi","12.1.0",None),
 "CustomJukebox":("bs-customjukebox","3.7.1",None),
 "JukeboxBedrock":("bs-customjukebox-bedrock-extension","2.4.0","f1WuusR1"),
 "GSit":("gsit","3.9.0",None),
 "ClickVillagers":("clickvillagers","paper-1.6.4",None),
 "CooperativeEndAccess":("cooperative-end-access","0.2.0",None),
 "InventoryRollbackPlus":("inventoryrollbackplus","1.8.6",None),
 "InvSeePlusPlus":("invsee-plus-plus","0.31.25",None),
 "LogBlock":("logblock","1.0.6",None),
 "NameColor":("namecolor","1.11.5",None),
 "JourneyMap":("journeymap","26.4.1-6.0.12+paper",None),
 "FastAsyncVoxelSniper":("fastasyncvoxelsniper","3.3.0",None),
 "VeinMiner":("veinminer","2.14.1",None),
 "VeinMinerEnchantment":("veinminer-enchantment","2.14.1",None),
 "SkBee":("skbee","3.26.0","FUHfTDWo"),
 "Skript-LuckPerms":("skript-luckperms","1.0.1-BETA","G4E37FMz"),
}
PROFILES={
 "native-via":(["ViaVersion"],False),
 "craftengine":(["CraftEngine"],False),
 "geyser":([],True),
 "protocol":(["ViaVersion","CraftEngine","packetevents","BedrockSkinRestorer"],True),
 "claims-worlds":(["GriefPrevention","LuckPerms","WorldGuard","FAWE","Multiverse-Core","Multiverse-Inventories","Multiverse-Portals","PlaceholderAPI"],False),
 "auth-library":(["AuthMe","SkinsRestorer","LuckPerms","PlaceholderAPI","NBTAPI"],False),
 "structures-models":(["BetterStructures","EliteMobs","BetterModel","FreeMinecraftModels","NPCPlugin","Chunky","ArenaRegen","PlaceholderAPI"],False),
 "enchant-craft":(["CraftEngine","SuperEnchants","Theosis","CrazyEnchantments","CustomCrafting","Scafall","CommandAPI","NBTAPI"],False),
 "jukebox-crossplay":(["CustomJukebox","JukeboxBedrock","packetevents"],True),
 "utility":(["GSit","ClickVillagers","CooperativeEndAccess","InventoryRollbackPlus","InvSeePlusPlus","LogBlock","NameColor","JourneyMap","LuckPerms","PlaceholderAPI"],False),
 "building-mining":(["FAWE","FastAsyncVoxelSniper","VeinMiner","VeinMinerEnchantment","NBTAPI"],False),
 "skript-release":(["Skript","SkBee","Skript-LuckPerms","LuckPerms"],False),
}
MC="26.4.1"; BUILD=93
VIA_WARN=re.compile(r"ViaVersion does not have any compatible versions for this server version",re.I)
BRIG=re.compile(r"Failed to register Brigadier commands|Failed to initialize Brigadier support",re.I)
# Only the known informational ViaVersion line is removed from the fatal warning gate.
# Brigadier remains a separate explicit degraded-function finding.
f.COMPAT_WARNING=BRIG
orig_check=f.check_output
orig_status=f.java_status

def status():
    info=orig_status()
    if info.get("version",{}).get("protocol")!=779:
        raise RuntimeError("Native Java status did not report protocol 779")
    f.note(REPORT,"Native Java status protocol 779 confirmed (not client login)")
    return info
f.java_status=status

def check(log,names,crossplay):
    if VIA_WARN.search(log):
        f.note(REPORT,"INFO: ViaVersion has no translation path to newest native server; not a standalone failure")
    if "ViaVersion" in names:
        if re.search(r"ViaVersion.*(?:detected server version|server version).*26\.4\.1",log,re.I):
            f.note(REPORT,"PASS: ViaVersion identified native 26.4.1")
        else:
            f.note(REPORT,"REVIEW: ViaVersion server detection line not found")
    for name in names:
        enabled=bool(re.search(r"Enabling\s+"+re.escape(name)+r"(?:\s+v|\s+|$)",log,re.I))
        disabled=bool(re.search(r"Disabling\s+"+re.escape(name)+r"(?:\s+v|\s+|$)",log,re.I))
        f.note(REPORT,f"PLUGIN {name}: {'DISABLED' if disabled else 'ENABLE_MARKER' if enabled else 'NO_ENABLE_MARKER'} (not functional approval)")
    if BRIG.search(log):
        f.note(REPORT,"DEGRADED: Brigadier command registration/suggestions; inspect component diagnostic")
    return orig_check(log,names,crossplay)
f.check_output=check

def select(label):
    slug,version,exact=CANDIDATES[label]
    project=f.api("https://api.modrinth.com/v2/project/"+quote(slug),"api.modrinth.com")
    if project.get("slug")!=slug: raise RuntimeError("Unexpected project slug")
    if exact:
        info=f.api("https://api.modrinth.com/v2/version/"+exact,"api.modrinth.com")
        if info.get("project_id")!=project["id"]: raise RuntimeError("Pinned artifact project mismatch")
        return project["id"],exact
    versions=f.api("https://api.modrinth.com/v2/project/"+project["id"]+"/version","api.modrinth.com")
    matches=[v for v in versions if v.get("version_number")==version and set(v.get("loaders",[]))&{"paper","spigot","bukkit"} and v.get("project_id")==project["id"]]
    if not matches: raise RuntimeError("Exact version and server platform not found")
    # Select exact target before generic candidates; Paper before compatible Bukkit/Spigot.
    def score(v):
        gv=v["game_versions"]
        return (2 if MC in gv else 1 if "26.4" in gv else 0, 1 if "paper" in v["loaders"] else 0)
    best=max(map(score,matches))
    matches=[v for v in matches if score(v)==best]
    if len(matches)!=1: raise RuntimeError("Ambiguous exact release; needs artifact ID")
    return project["id"],matches[0]["id"]

def main():
    global REPORT
    os.umask(0o077)
    profile=sys.argv[1]
    labels,crossplay=PROFILES[profile]
    out=Path("test-output").resolve()
    out.mkdir(exist_ok=True)
    REPORT=out/"compat-report.txt"; log=out/"compat-console.log"
    REPORT.write_text(f"Paper {MC} #{BUILD} Public synthetic group {profile}. No production data.\n")
    failures=[]
    try:
        with tempfile.TemporaryDirectory(prefix="public-compat-") as tmp:
            server=Path(tmp); plugs=server/"plugins"; plugs.mkdir()
            f.paper(server,MC,BUILD,REPORT)
            names=[]
            for label in labels:
                dest=plugs/(label+".jar")
                try:
                    f.PUBLIC[label]=select(label)
                    f.modrinth(plugs,label,MC,REPORT)
                    name=stack.descriptor_name(dest)
                    if name.casefold() in {n.casefold() for n in names}: raise RuntimeError("Duplicate plugin descriptor")
                    names.append(name)
                    f.note(REPORT,f"ARTIFACT {label}: {name}, verified checksum and IOC screened")
                except Exception as e:
                    dest.unlink(missing_ok=True)
                    failures.append(label)
                    f.note(REPORT,f"ARTIFACT_BLOCKED {label}: {type(e).__name__}: "+(str(e) if not f.SENSITIVE.search(str(e)) else "[redacted]"))
            if crossplay:
                f.geyser_plugin(plugs,"geyser","2.13.0-SNAPSHOT",1358,"Geyser-Spigot",REPORT)
                f.geyser_plugin(plugs,"floodgate","2.2.5-SNAPSHOT",143,"floodgate",REPORT)
            f.prepare(server,names,crossplay)
            f.run(server,REPORT,log,names,crossplay)
        if failures:
            f.note(REPORT,"INCOMPLETE: one or more artifacts unavailable; others were tested.")
            return 2
        return 0
    except Exception as e:
        f.note(REPORT,"FAIL: "+type(e).__name__+": "+(str(e) if not f.SENSITIVE.search(str(e)) else "[redacted]"))
        return 1
    finally:
        if log.exists():
            lines=log.read_text(encoding="utf8",errors="replace").splitlines()
            keep=[l for l in lines if re.search(r"\b(?:ERROR|WARN|FATAL)\]:|Exception|Enabling |Disabling |Done \(|detected server version|TESTLAB-SKRIPT-OK|Unknown/missing dependency|Could not load",l,re.I) and not f.SENSITIVE.search(l)]
            (out/"compat-diagnostics.txt").write_text("\n".join(keep[-420:])+"\n")
if __name__=="__main__": raise SystemExit(main())
