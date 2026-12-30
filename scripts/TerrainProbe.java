import com.sk89q.worldedit.util.SideEffect;
import com.sk89q.worldedit.util.SideEffectSet;
import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.regions.CuboidRegion;
import com.sk89q.worldedit.world.biome.BiomeTypes;
import com.sk89q.worldedit.world.block.BlockTypes;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.plugin.java.JavaPlugin;

public final class TerrainProbe extends JavaPlugin {
    private void mark(String name, boolean ok) {
        getLogger().info("EC_TERRAIN_" + name + "=" + ok);
    }

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, this::start, 40L);
    }

    private String raw(org.bukkit.World world, int y, String phase) {
        try {
            Object level = world.getClass().getMethod("getHandle").invoke(world);
            Object chunk = level.getClass().getMethod("getChunk", int.class, int.class).invoke(level, 0, 0);
            Object[] sections = (Object[]) chunk.getClass().getMethod("getSections").invoke(chunk);
            int index = (y >> 4) - (world.getMinHeight() >> 4);
            Object section = sections[index];
            Object palette = section.getClass().getMethod("getBiomes").invoke(section);
            Object holder = Class.forName("net.minecraft.world.level.chunk.PalettedContainerRO")
                    .getMethod("get", int.class, int.class, int.class)
                    .invoke(palette, 6, y & 15, 6);
            String key = Class.forName("net.minecraft.core.Holder").getMethod("unwrapKey").invoke(holder).toString();
            getLogger().info("palette " + phase + " section=" + index + " raw=" + key
                    + " bukkit=" + world.getBiome(6,y,6).getKey());
            return key;
        } catch (ReflectiveOperationException error) {
            throw new IllegalStateException(error);
        }
    }

    private void start() {
        var world = Bukkit.getWorld("synthetic-world");
        var settings = com.fastasyncworldedit.core.configuration.Settings.settings().EXPERIMENTAL;
        getLogger().info("ALLOW_TICK_FLUIDS before=" + settings.ALLOW_TICK_FLUIDS);
        settings.ALLOW_TICK_FLUIDS = true;
        var target = BukkitAdapter.adapt(world);
        var we = WorldEdit.getInstance();
        int y = world.getMaxHeight() - 18;
        world.getChunkAt(0, 0).addPluginChunkTicket(this);
        var pos = BlockVector3.at(6, y, 6);
        var before = world.getBiome(6, y, 6);
        var neighbor = world.getBiome(10, y, 6);
        var replacement = before == org.bukkit.block.Biome.DESERT ? BiomeTypes.PLAINS : BiomeTypes.DESERT;
        var expected = BukkitAdapter.adapt(replacement);
        var initial = raw(world, y, "initial");
        world.setBiome(6,y,6,expected);
        var changed = raw(world, y, "bukkit");
        world.setBiome(6,y,6,before);
        var reset = raw(world, y, "reset");
        mark("CONTROL", !initial.equals(changed) && reset.equals(initial));
        var floor = world.getBlockAt(10, world.getMinHeight(), 10);
        var control = floor.getRelative(1, 0, 0);
        var original = floor.getType();
        if (original != Material.BEDROCK) throw new IllegalStateException("Expected bedrock");
        floor.setType(Material.GOLD_BLOCK, false);
        control.setType(Material.IRON_BLOCK, false);
        for (int x : new int[]{2, 6, 10, 14}) {
            for (int dx = -1; dx <= 2; dx++)
                for (int dz = -1; dz <= 1; dz++)
                    for (int dy = -1; dy <= 1; dy++)
                        if (dy != 0 || dz != 0 || dx < 0 || dx > 1)
                            world.getBlockAt(x + dx, y + dy, 11 + dz).setType(Material.GLASS, false);
        }
        world.getBlockAt(6,y,11).setType(Material.WATER, true);
        world.getBlockAt(14,y,11).setType(Material.LAVA, true);
        try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
            getLogger().info("setBiome accepted=" + edit.setBiome(pos, replacement));
        }
        try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
            edit.setBlock(BlockVector3.at(2,y,11), BlockTypes.WATER.getDefaultState());
            edit.setBlock(BlockVector3.at(10,y,11), BlockTypes.LAVA.getDefaultState());
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
        Bukkit.getScheduler().runTaskLater(this, () -> {
            getLogger().info("biome before=" + before.getKey() + " expected=" + expected.getKey() + " actual=" +
                    world.getBiome(6,y,6).getKey() + " neighbor=" + neighbor.getKey() + " now=" + world.getBiome(10,y,6).getKey());
            for (int x : new int[]{2,6,10,14})
                getLogger().info("channel=" + x + " source=" + world.getBlockAt(x,y,11).getBlockData()
                        + " flow=" + world.getBlockAt(x+1,y,11).getBlockData());
            getLogger().info("FAWE biome=" + target.getBiome(pos).id());
            mark("PALETTE", changed.equals(raw(world,y,"fawe")));
            mark("BIOME", world.getBiome(6,y,6) == expected && world.getBiome(10,y,6) == neighbor);
            mark("WATER", world.getBlockAt(2,y,11).getType() == Material.WATER &&
                    world.getBlockAt(3,y,11).getType() == Material.WATER);
            mark("LAVA", world.getBlockAt(10,y,11).getType() == Material.LAVA &&
                    world.getBlockAt(11,y,11).getType() == Material.LAVA);
            try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
                edit.setBiome(pos, BukkitAdapter.adapt(before));
            }
            Bukkit.getScheduler().runTaskLater(this, () -> {
                getLogger().info("restore actual=" + world.getBiome(6,y,6).getKey() + " neighbor=" + world.getBiome(10,y,6).getKey());
                mark("RAW_RESTORE", initial.equals(raw(world,y,"restore")));
                mark("RESTORE", world.getBiome(6,y,6) == before && world.getBiome(10,y,6) == neighbor);
                var p = BlockVector3.at(10, floor.getY(), 10);
                Bukkit.getScheduler().runTaskAsynchronously(this, () -> {
                    try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
                        var owner = java.util.Arrays.stream(edit.getClass().getMethods())
                                .filter(m -> m.getName().equals("regenerateChunk") && m.getParameterCount() == 4)
                                .findFirst().orElseThrow().getDeclaringClass();
                        getLogger().info("regenerateChunk owner=" + owner.getName());
                        getLogger().info("session world=" + edit.getWorld().getClass().getName());
                        mark("REGEN", edit.regenerate(new CuboidRegion(target, p, p)));
                    }
                    Bukkit.getScheduler().runTaskLater(this, () ->
                        {
                            getLogger().info("regen target=" + floor.getType() + " control=" + control.getType());
                            mark("BOUNDARY", floor.getType() == original && control.getType() == Material.IRON_BLOCK);
                        }, 100L);
                });
            }, 30L);
        }, 90L);
    }
}
