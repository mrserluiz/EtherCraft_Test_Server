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

    private void start() {
        var world = Bukkit.getWorld("synthetic-world");
        var target = BukkitAdapter.adapt(world);
        var we = WorldEdit.getInstance();
        int y = world.getMaxHeight() - 18;
        world.getChunkAt(0, 0).addPluginChunkTicket(this);
        var pos = BlockVector3.at(4, y, 4);
        var before = world.getBiome(4, y, 4);
        var neighbor = world.getBiome(8, y, 4);
        var replacement = before == org.bukkit.block.Biome.DESERT ? BiomeTypes.PLAINS : BiomeTypes.DESERT;
        var expected = BukkitAdapter.adapt(replacement);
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
            edit.setBiome(pos, replacement);
            edit.setBlock(BlockVector3.at(2,y,11), BlockTypes.WATER.getDefaultState());
            edit.setBlock(BlockVector3.at(10,y,11), BlockTypes.LAVA.getDefaultState());
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
        Bukkit.getScheduler().runTaskLater(this, () -> {
            getLogger().info("biome before=" + before.getKey() + " expected=" + expected.getKey() + " actual=" +
                    world.getBiome(4,y,4).getKey() + " neighbor=" + neighbor.getKey() + " now=" + world.getBiome(8,y,4).getKey());
            for (int x : new int[]{2,6,10,14})
                getLogger().info("channel=" + x + " source=" + world.getBlockAt(x,y,11).getBlockData()
                        + " flow=" + world.getBlockAt(x+1,y,11).getBlockData());
            mark("BIOME", world.getBiome(4,y,4) == expected && world.getBiome(8,y,4) == neighbor);
            mark("WATER", world.getBlockAt(2,y,11).getType() == Material.WATER &&
                    world.getBlockAt(3,y,11).getType() == Material.WATER);
            mark("LAVA", world.getBlockAt(10,y,11).getType() == Material.LAVA &&
                    world.getBlockAt(11,y,11).getType() == Material.LAVA);
            try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
                edit.setBiome(pos, BukkitAdapter.adapt(before));
            }
            Bukkit.getScheduler().runTaskLater(this, () -> {
                mark("RESTORE", world.getBiome(4,y,4) == before && world.getBiome(8,y,4) == neighbor);
                var p = BlockVector3.at(10, floor.getY(), 10);
                Bukkit.getScheduler().runTaskAsynchronously(this, () -> {
                    try (var edit = we.newEditSessionBuilder().world(target).fastMode(false).setSideEffectSet(SideEffectSet.defaults().with(SideEffect.NEIGHBORS)).build()) {
                        mark("REGEN", target.regenerate(new CuboidRegion(target, p, p), edit));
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
