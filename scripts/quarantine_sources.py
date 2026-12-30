"""Pinned public sources from stock-revalidation at e2147b7."""
import importlib.util, json, os, re, sys
from pathlib import Path
spec=importlib.util.spec_from_file_location("m",Path("scripts/compat-264-matrix.py"))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

pins=json.loads("{\"ArenaRegen\":\"nTtiSXbc\",\"AuthMe\":\"KsbSNRYB\",\"BedrockSkinRestorer\":\"2vOGqf1T\",\"BetterModel\":\"DRs1erxG\",\"BetterStructures\":\"8VfWiqnB\",\"Chunky\":\"OHR5NWjD\",\"ClickVillagers\":\"doOhiqAV\",\"CommandAPI\":\"Niu5FiSP\",\"CooperativeEndAccess\":\"5RWHoklT\",\"CraftEngine\":\"BhXprWvD\",\"CrazyEnchantments\":\"QFgPeo62\",\"CustomCrafting\":\"i30vxjtd\",\"CustomJukebox\":\"EpWDkaHk\",\"JukeboxBedrock\":\"f1WuusR1\",\"EliteMobs\":\"aIwbFXcS\",\"FastAsyncVoxelSniper\":\"QHQzl9bA\",\"FAWE\":\"lmHhJ4ZF\",\"FreeMinecraftModels\":\"D3ligRHI\",\"GriefPrevention\":\"MtwPHMAS\",\"GSit\":\"qANr4L2u\",\"InventoryRollbackPlus\":\"XwGZ4WVN\",\"InvSeePlusPlus\":\"VXT4oXVP\",\"JourneyMap\":\"CAl1ZnhQ\",\"LogBlock\":\"vzbpJiuM\",\"LuckPerms\":\"kDV5uNjT\",\"Multiverse-Core\":\"2KFzaPNh\",\"Multiverse-Inventories\":\"HfOi4VU9\",\"Multiverse-Portals\":\"otf0vOqh\",\"NameColor\":\"qMag2ncy\",\"NBTAPI\":\"YbFHnngu\",\"NPCPlugin\":\"w1zXnNxx\",\"packetevents\":\"qayhOCO2\",\"PlaceholderAPI\":\"pIvQcXW8\",\"Scafall\":\"uipLMRk4\",\"SkBee\":\"FUHfTDWo\",\"SkinsRestorer\":\"kDI5xf0m\",\"Skript\":\"Wd3A3JB4\",\"Skript-LuckPerms\":\"G4E37FMz\",\"SuperEnchants\":\"w1irut0N\",\"Theosis\":\"LtlZzJjI\",\"VeinMiner\":\"SFHXVWPw\",\"VeinMinerEnchantment\":\"8PcSaPJW\",\"ViaVersion\":\"1pHnnvih\",\"WorldEdit\":\"zKJ4fmA9\",\"WorldGuard\":\"dsmlZDF4\"}")
m.CANDIDATES.update(json.loads("{\"WorldEdit\":[\"worldedit\",\"7.4.7-beta-01\",\"zKJ4fmA9\"],\"BedrockGUI\":[\"bedrockgui\",\"2.0.12\",\"1Tn4voJu\"],\"BetterBedrockMenus\":[\"better-bedrock-menus\",\"0.5.4\",\"xIhCeUq6\"],\"Accessory\":[\"accessory-plus\",\"4.0.1\",\"p727KwYn\"],\"ClearLaggEnhanced\":[\"clearlaggenhanced\",\"26.12.1\",\"35Q38yrA\"],\"ESU\":[\"esu\",\"1.2.1-dev-3\",\"38QyDbD7\"],\"BreweryX\":[\"breweryx\",\"3.7.1\",\"XmLbPZhp\"],\"BreweryXRecipes\":[\"breweryxrecipes\",\"1.1.0\",\"ZHVOgbjS\"],\"PlugManX\":[\"plugmanx\",\"3.2.1\",\"j22EUw2Y\"]}"))
m.CANDIDATES.update(json.loads("{\"AutoItemInActionbar\":[\"autoiteminactionbar\",\"1.1.6\",\"ja2M2HTj\"],\"BetterHud\":[\"betterhud2\",\"2.2.0-SNAPSHOT-449\",\"VHVKage9\"],\"BKCommonLib\":[\"bkcommonlib\",\"2.0.6\",\"lpunhIFN\"],\"BPREFIX\":[\"bprefix\",\"1.1.1\",\"IVZtecoj\"],\"Coder\":[\"coder\",\"2.4.5\",\"YFv1vHPK\"],\"ConsoleSpamFixReborn\":[\"iXA8b67S\",\"2.1.0\",\"4PxR2f7j\"],\"DrMap\":[\"drmap\",\"1.1.0\",null],\"FastLoginPlus\":[\"fastloginplus\",\"1.5.1-3d68e7d-bukkit\",null],\"FixLag\":[\"fixlag\",\"3.17\",\"xR6x8PFa\"],\"Foodcreft\":[\"foodcreft\",\"1.4\",\"rk9Ql9Kp\"],\"FunnyJoinLeaveMessages\":[\"funny-join-leave-messages\",\"1.0\",\"XF8cSHgI\"],\"GivePet\":[\"givepet\",\"1.0.0\",\"oB1rC3yc\"],\"KeepIllegalBlocks\":[\"keep-illegal-blocks\",\"1.5.1-mc1.20.6\",\"ay8wGfwf\"],\"MinerTrack\":[\"minertrack\",\"2.1.2.0+bukkit\",\"Iv7993pf\"],\"MiniMOTD\":[\"minimotd\",\"2.2.5\",null],\"NametagHider\":[\"nametaghider\",\"1.1-26.2\",\"ZPJjvYuU\"],\"OnePlayerSleep\":[\"oneplayersleepgg\",\"4.1.0\",\"JwSofX5c\"],\"PetProtector\":[\"petprotector\",\"2.0.0\",\"ZR61Lh36\"],\"TotemRituals\":[\"totem-rituals\",\"2.1.34\",\"rMpM35EN\"],\"Skript-Particle\":[\"skript-particle\",\"1.4.1\",\"Jh6dFJmx\"],\"Skript-Variables\":[\"skript-variables\",\"1.1.1-beta\",\"JrZFFOZW\"],\"Skript-WorldEdit\":[\"skript-worldedit\",\"1.1.6\",\"o1I5dyqb\"],\"TrainCarts\":[\"traincarts\",\"2.0.5\",null],\"WorldAccessBlocker\":[\"worldaccessblocker\",\"0.11.0\",\"fHsdKPj9\"],\"WorldEditSelectionViewer\":[\"worldedit-selection-viewer\",\"1.5\",\"5qnRJWZR\"],\"ZorythAIBoss\":[\"zorythaiboss\",\"1.9\",\"wTT87IrV\"]}"))
for label in m.CANDIDATES:
    slug, number, exact=m.CANDIDATES[label]
    if label in pins: m.CANDIDATES[label]=(slug,number,pins[label])
m.PROFILES.update(json.loads("{\"new-utilities\":[[\"AutoItemInActionbar\",\"BPREFIX\",\"Coder\",\"ConsoleSpamFixReborn\",\"DrMap\",\"FixLag\",\"FunnyJoinLeaveMessages\",\"KeepIllegalBlocks\",\"MiniMOTD\",\"NametagHider\",\"OnePlayerSleep\",\"WorldAccessBlocker\",\"WorldEditSelectionViewer\",\"ProtocolLib\",\"WorldEdit\",\"LuckPerms\",\"PlaceholderAPI\"],false],\"new-gameplay\":[[\"Foodcreft\",\"GivePet\",\"MinerTrack\",\"PetProtector\",\"TotemRituals\",\"ZorythAIBoss\",\"LuckPerms\",\"PlaceholderAPI\",\"Vault\",\"NBTAPI\"],false],\"new-transport\":[[\"BKCommonLib\",\"TrainCarts\",\"WorldEdit\",\"Multiverse-Core\",\"Vault\"],false],\"new-dependency\":[[\"Vault\",\"ProtocolLib\",\"FastLoginPlus\",\"BetterHud\",\"AuthMe\",\"LuckPerms\",\"EssentialsX\",\"PlaceholderAPI\",\"packetevents\"],true],\"new-skript\":[[\"Skript\",\"SkBee\",\"Skript-LuckPerms\",\"Skript-Particle\",\"Skript-Reflect\",\"Skript-Variables\",\"Skript-WorldEdit\",\"Skript-YAML\",\"WorldEdit\",\"LuckPerms\"],false],\"expanded-crossplay\":[[\"ViaVersion\",\"packetevents\",\"WorldEdit\",\"WorldGuard\",\"GriefPrevention\",\"LuckPerms\",\"PlaceholderAPI\",\"Multiverse-Core\",\"Multiverse-Inventories\",\"Multiverse-Portals\",\"BetterStructures\",\"AuthMe\",\"SkinsRestorer\",\"NBTAPI\",\"EliteMobs\",\"BetterModel\",\"FreeMinecraftModels\",\"NPCPlugin\",\"Chunky\",\"ArenaRegen\",\"SuperEnchants\",\"Theosis\",\"CrazyEnchantments\",\"CustomCrafting\",\"Scafall\",\"CommandAPI\",\"GSit\",\"ClickVillagers\",\"CooperativeEndAccess\",\"InvSeePlusPlus\",\"LogBlock\",\"NameColor\",\"JourneyMap\",\"VeinMiner\",\"VeinMinerEnchantment\",\"EssentialsX\",\"EssentialsXChat\",\"EssentialsXSpawn\",\"Accessory\",\"ClearLaggEnhanced\",\"ESU\",\"BreweryX\",\"BreweryXRecipes\",\"PlugManX\",\"CraftEngine\",\"CustomJukebox\",\"JukeboxBedrock\",\"BedrockSkinRestorer\",\"BedrockGUI\",\"BetterBedrockMenus\",\"AutoItemInActionbar\",\"BetterHud\",\"BKCommonLib\",\"BPREFIX\",\"Coder\",\"ConsoleSpamFixReborn\",\"DrMap\",\"FastLoginPlus\",\"FixLag\",\"Foodcreft\",\"FunnyJoinLeaveMessages\",\"GivePet\",\"KeepIllegalBlocks\",\"MinerTrack\",\"MiniMOTD\",\"NametagHider\",\"OnePlayerSleep\",\"PetProtector\",\"TotemRituals\",\"TrainCarts\",\"WorldAccessBlocker\",\"WorldEditSelectionViewer\",\"ZorythAIBoss\",\"Vault\",\"ProtocolLib\"],true],\"expanded-all-original-deps\":[[\"ViaVersion\",\"packetevents\",\"WorldGuard\",\"GriefPrevention\",\"LuckPerms\",\"PlaceholderAPI\",\"Multiverse-Core\",\"Multiverse-Inventories\",\"Multiverse-Portals\",\"BetterStructures\",\"AuthMe\",\"SkinsRestorer\",\"NBTAPI\",\"EliteMobs\",\"BetterModel\",\"FreeMinecraftModels\",\"NPCPlugin\",\"Chunky\",\"ArenaRegen\",\"SuperEnchants\",\"Theosis\",\"CrazyEnchantments\",\"CustomCrafting\",\"Scafall\",\"CommandAPI\",\"GSit\",\"ClickVillagers\",\"CooperativeEndAccess\",\"InvSeePlusPlus\",\"LogBlock\",\"NameColor\",\"JourneyMap\",\"VeinMiner\",\"VeinMinerEnchantment\",\"EssentialsX\",\"EssentialsXChat\",\"EssentialsXSpawn\",\"Accessory\",\"ClearLaggEnhanced\",\"ESU\",\"BreweryX\",\"BreweryXRecipes\",\"PlugManX\",\"CraftEngine\",\"CustomJukebox\",\"JukeboxBedrock\",\"BedrockSkinRestorer\",\"BedrockGUI\",\"BetterBedrockMenus\",\"InventoryRollbackPlus\",\"Skript\",\"SkBee\",\"Skript-LuckPerms\",\"FAWE\",\"FastAsyncVoxelSniper\",\"AutoItemInActionbar\",\"BetterHud\",\"BKCommonLib\",\"BPREFIX\",\"Coder\",\"ConsoleSpamFixReborn\",\"DrMap\",\"FastLoginPlus\",\"FixLag\",\"Foodcreft\",\"FunnyJoinLeaveMessages\",\"GivePet\",\"KeepIllegalBlocks\",\"MinerTrack\",\"MiniMOTD\",\"NametagHider\",\"OnePlayerSleep\",\"PetProtector\",\"TotemRituals\",\"Skript-Particle\",\"Skript-Variables\",\"Skript-WorldEdit\",\"TrainCarts\",\"WorldAccessBlocker\",\"WorldEditSelectionViewer\",\"ZorythAIBoss\",\"Vault\",\"ProtocolLib\",\"Skript-Reflect\",\"Skript-YAML\"],true]}"))
essentials={
 "EssentialsX":"0ca91cd8bdc0f05cdfa38f3d891bb51638f499ed02448259d5d677f566e0347f",
 "EssentialsXChat":"8df0c8bcc070cf0595938c5097454f2eeb394edcb1de862c8bba6177997d9de8",
 "EssentialsXSpawn":"3b11106ea6d0ef1d977676df9a780e0be378302154a997c7da4aefa3691da064"}
github_candidates=json.loads("{\"Vault\":[\"MilkBowl/Vault\",\"1.7.3\",\"Vault\\\\.jar\"],\"ProtocolLib\":[\"dmulloy2/ProtocolLib\",\"dev-build\",\"ProtocolLib\\\\.jar\"],\"Skript-Reflect\":[\"SkriptLang/skript-reflect\",\"v2.6.3\",\"skript-reflect[-_]?2\\\\.6\\\\.3\\\\.jar\"],\"Skript-YAML\":[\"Sashie/skript-yaml\",\"v1.7.2\",\"skript-yaml[-_]?1\\\\.7\\\\.2\\\\.jar\"]}")
select_orig=m.select; dl_orig=m.f.modrinth
def select(label):
    if label in essentials: return ("EssentialsX/Essentials","2.22.1")
    if label in github_candidates: return tuple(github_candidates[label][:2])
    if label=="ConsoleSpamFixReborn":
        project=m.f.api("https://api.modrinth.com/v2/project/iXA8b67S","api.modrinth.com")
        version=m.f.api("https://api.modrinth.com/v2/version/4PxR2f7j","api.modrinth.com")
        if project["id"]!="iXA8b67S" or version["project_id"]!=project["id"]: raise RuntimeError("Unexpected project identity")
        return project["id"],version["id"]
    return select_orig(label)
m.select=select
def download(plugs,label,mc,report):
    if label in github_candidates:
        repo,tag,pattern=github_candidates[label]
        from urllib.parse import quote
        release=m.f.api("https://api.github.com/repos/"+repo+"/releases/tags/"+quote(tag,safe=""),"api.github.com")
        if release["tag_name"]!=tag: raise RuntimeError("Unexpected release tag")
        artifacts=[a for a in release.get("assets",[]) if re.fullmatch(pattern,a["name"],re.I)]
        if len(artifacts)!=1: raise RuntimeError("Exact single upstream JAR unavailable")
        a=artifacts[0]
        digest=a.get("digest") or ""
        if not re.fullmatch(r"sha256:[0-9a-f]{64}",digest): raise RuntimeError("No upstream SHA-256 digest; not executed")
        m.f.download(a["browser_download_url"],{"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"},digest.split(":")[1],"sha256",plugs/(label+".jar"),True)
        m.f.note(report,label+" "+repo+" tag="+tag+" asset="+str(a["id"])+" "+digest)
        return
    if label not in essentials:
        pid, vid=m.f.PUBLIC[label]
        info=m.f.api("https://api.modrinth.com/v2/version/"+vid,"api.modrinth.com")
        m.f.note(report,"EXACT_METADATA "+label+" "+mc+"="+str(mc in info["game_versions"])+"; declared="+",".join(info["game_versions"]))
        return dl_orig(plugs,label,mc,report)
    url="https://github.com/EssentialsX/Essentials/releases/download/2.22.1/"+label+"-2.22.1.jar"
    m.f.download(url,{"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"},essentials[label],"sha256",plugs/(label+".jar"),True)
    m.f.note(report,label+" 2.22.1 SHA-256="+essentials[label])
m.f.modrinth=download

# Exact Paper release previously selected by compat-264-minimotd.yml.
m.CANDIDATES["MiniMOTD"] = ("minimotd", "2.2.5", "Ch5nDFAs")
m.CANDIDATES["CraftEngine"] = ("craftengine", "26.12.2", None)
