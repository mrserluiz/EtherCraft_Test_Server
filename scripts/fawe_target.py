# TestLab only. Run inside pinned FAWE source checkout.
from pathlib import Path
import shutil
root=Path("worldedit-bukkit/adapters")
src=root/"adapter-26.3"
dst=root/"adapter-26.4.1"
shutil.copytree(src,dst,ignore=shutil.ignore_patterns("build",".gradle"))
for p in list(dst.rglob("*.java")):
    t=p.read_text().replace("v26_3","v26_4_1")
    q=Path(str(p).replace("/v26_3/","/v26_4_1/"))
    q.parent.mkdir(parents=True,exist_ok=True)
    q.write_text(t)
    if q!=p: p.unlink()
# EC-P015: target compiler confirms Structure.generate no longer accepts reference count.
for name,old,new in [
    ("PaperweightAdapter.java","chunkPos, 0,","chunkPos,"),
    ("PaperweightFaweAdapter.java","chunkPos,\n                        0,","chunkPos,")
]:
    p=next(dst.rglob(name))
    t=p.read_text()
    start=t.index("structure.generate(")
    end=t.index(");",start)
    call=t[start:end]
    assert call.count(old)==1, name
    p.write_text(t[:start]+call.replace(old,new)+t[end:])
# EC-P017: ProblemReporter.Error is the target functional error subtype.
for name,count in [("LinValueInput.java",6),("LinValueOutput.java",3)]:
    p=next(dst.rglob(name))
    t=p.read_text()
    assert t.count(".report(() ->")==count, name
    p.write_text(t.replace(".report(() ->",".reportError(() ->"))
# EC-P018: Paper target exposes ChunkAccess.getBiome(int,int,int).
p=next(dst.rglob("PaperweightAdapter.java"))
t=p.read_text()
assert t.count("chunk.getNoiseBiome(")==2
p.write_text(t.replace("chunk.getNoiseBiome(","chunk.getBiome("))
# EC-P019: verified target biome API names; preserve delegation.
for name, pairs in [
    ("PaperweightChunkAccessProxy.java",[("getNoiseBiome(","getBiome("),("fillBiomesFromNoise(","fillBiomes(")]),
    ("FaweBlockStateListPopulator.java",[("getUncachedNoiseBiome(","getUncachedBiome(")]),
    ("PaperweightRegen.java",[("getUncachedNoiseBiome(","getUncachedBiome(")])
]:
    p=next(dst.rglob(name))
    t=p.read_text()
    for old,new in pairs:
        assert old in t, (name,old)
        t=t.replace(old,new)
    p.write_text(t)
# EC-P020: target collector and section biome APIs.
for name,old,new in [
    ("PaperweightLoggingProblemReporter.java","!delegate.isEmpty()","delegate.hasAnyProblems()"),
    ("PaperweightGetBlocks.java","section.getNoiseBiome(","section.getBiome(")
]:
    p=next(dst.rglob(name))
    t=p.read_text()
    assert t.count(old)==1, (name,old)
    p.write_text(t.replace(old,new))
p=dst/"build.gradle.kts"
p.write_text(p.read_text().replace("26.3.build.+","26.4.1.build.93-beta"))
p=Path("settings.gradle.kts")
t=p.read_text()
assert '"26.2", "26.3"' in t
p.write_text(t.replace('"26.2", "26.3"','"26.2", "26.3", "26.4.1"'))

# EC-P021. ServerLevel on build 93 receives world generation settings
# directly. Both call sites already supply them, including the regen seed.
import re


def replace_one(name, pattern, replacement):
    path = next(dst.rglob(name))
    result, hits = re.subn(pattern, replacement, path.read_text())
    if hits != 1:
        raise ValueError((name, pattern, hits))
    path.write_text(result)


replace_one("PaperweightAdapter.java", r" +originalWorld\.isDebug\(\),\n +originalWorld\.getSeed\(\),\n", "")
replace_one("PaperweightRegen.java", r" +originalServerWorld\.isDebug\(\),\n +seed,\n", "")
replace_one("PaperweightLevelProxy.java", r"null, true, 0L, null, true,", "null, null, true,")

# Legacy SpigotConfig is absent on Paper 93. Keep the upstream optional
# configuration behavior when that class is present, using public fields.
replace_one("PaperweightAdapter.java", r"import org.spigotmc.SpigotConfig;\n", "")
replace_one("PaperweightAdapter.java", r'Class.forName\("org.spigotmc.SpigotConfig"\);\s+SpigotConfig.config.set',
            'var legacy = Class.forName("org.spigotmc.SpigotConfig");\n'
            '            ((org.bukkit.configuration.Configuration) legacy.getField("config").get(null)).set')
replace_one("PaperweightAdapter.java", r"(?<=ClassNotFoundException ignored\) \{\n            )// It's fine if we couldn't set it\s+\}",
            '// Optional on Paper.\n        } catch (ReflectiveOperationException failure) {\n'
            '            throw new IllegalStateException(failure);\n        }')

# Structure generation can return null. Reject empty piece sets before bounds access.
for name in ("PaperweightAdapter.java", "PaperweightFaweAdapter.java"):
    replace_one(name, r"!structureStart\.isValid\(\)", "structureStart == null || structureStart.getPieces().isEmpty()")

# Removed target methods have no delegation endpoint. Keep getBiome and
# getUncachedBiome delegation from EC-P019.
replace_one("PaperweightChunkAccessProxy.java", r"import net.minecraft.world.level.levelgen.BelowZeroRetrogen;\n", "")
for name, method in [("PaperweightChunkAccessProxy.java", "getBelowZeroRetrogen"),
                     ("FaweBlockStateListPopulator.java", "getBiomeManager")]:
    replace_one(name, r"    @Override\n(?:    @\w+\n)?    public [^\n]* " + method +
                r"\(\) \{\s+return (?:parent|world)\." + method + r"\(\);\s+\}", "")

# Level is a state property. Schedule the tick with the unified target fluid.
replace_one("PaperweightPostProcessor.java", r"import com.fastasyncworldedit.core.registry.state.PropertyKey;\n", "")
for fluid in ("LAVA", "WATER"):
    replace_one("PaperweightPostProcessor.java",
                r"\(int\) replacedState.getState\(PropertyKey.LEVEL\) == 0 \? Fluids." + fluid + " : Fluids.FLOWING_" + fluid,
                "Fluids." + fluid)

# EC-P022. Exact world_version in Mojang's verified 26.4.1 version.json.
replace_one("PaperweightAdapter.java",
            r"if \(dataVersion != Constants.DATA_VERSION_MC_26_3\) \{[^{}]*\{[^{}]*\}[^{}]*\}",
            'if (dataVersion != 5141) {\n            throw new RuntimeException("Expected 26.4.1 data version 5141");\n        }')

# EC-P023: Paper 26.4.1 uses block coordinates. FAWE queues 4^3 cells.
replace_one("PaperweightAdapter.java", re.escape("chunk.getBiome(x >> 2, y >> 2, z >> 2)"),
            "chunk.getBiome(x, y, z)")
replace_one("PaperweightGetBlocks.java", re.escape("section.getBiome(x >> 2, (y & 15) >> 2, z >> 2)"),
            "section.getBiome(x & 15, y & 15, z & 15)")
for name, field in [("PaperweightGetBlocks.java", "sectionBiomes"),
                    ("PaperweightPlatformAdapter.java", "biomes")]:
    replace_one(name, r"for \(int y = 0(?:, index = 0)?; y < 4; y\+\+\) \{\s*"
                r"for \(int z = 0; z < 4; z\+\+\) \{\s*"
                r"for \(int x = 0; x < 4; x\+\+, index\+\+\) \{\s*"
                + re.escape("BiomeType biomeType = " + field + "[index];"),
                """for (int y = 0; y < 16; y++) {
            for (int z = 0; z < 16; z++) {
                for (int x = 0; x < 16; x++) {
                    BiomeType biomeType = """ + field + """[((y >> 2) << 4) | ((z >> 2) << 2) | (x >> 2)];""")
replace_one("PaperweightPlatformAdapter.java", re.escape("MathMan.longArrayLength(bitsPerEntryNonZero, 64)"),
            "MathMan.longArrayLength(bitsPerEntryNonZero, 4096)")
replace_one("PaperweightPlatformAdapter.java", re.escape("new LinkedList<>(Set.of(biomes))"),
            "new java.util.LinkedHashSet<>(java.util.Arrays.asList(biomes))")
replace_one("PaperweightPlatformAdapter.java", r"int index = 0;\s*(?=for \(int y = 0; y < 16; y\+\+\) \{\s*for \(int z = 0; z < 16; z\+\+\) \{\s*for \(int x = 0; x < 16; x\+\+\) \{\s*BiomeType biomeType)", "")

# EC-P024: the legacy chunk loop increments changes even if regenerateChunk
# returns false. Use the region-aware platform adapter for default regeneration
# on Bukkit worlds, retaining this session as the destination and its history.
session = Path("worldedit-core/src/main/java/com/sk89q/worldedit/EditSession.java")
text = session.read_text()
signature = "public boolean regenerate(Region region, BiomeType biome, Long seed) {"
assert text.count(signature) == 1
session.write_text(text.replace(signature, signature + """
        if (biome == null && seed == null && world != null
                && world.getClass().getName().equals("com.sk89q.worldedit.bukkit.BukkitWorld")) {
            boolean regenerated = world.regenerate(region, this);
            flushQueue();
            return regenerated;
        }"""))
