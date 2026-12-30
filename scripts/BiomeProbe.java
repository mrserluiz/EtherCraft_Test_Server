import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.world.biome.BiomeTypes;
import org.bukkit.Bukkit;
import org.bukkit.World;
import org.bukkit.block.Biome;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Files;
import java.nio.file.Path;

public final class BiomeProbe extends JavaPlugin {
    private Biome expected(int x, int y, int z, boolean edited) {
        if (x >= 12 && y >= -20 && z >= 12)
            return edited ? Biome.DESERT : Biome.PLAINS;
        return ((x + y + z) & 1) == 0 ? Biome.FOREST : Biome.SAVANNA;
    }

    private void inspect(World world, boolean edited, boolean seed) {
        int failures = 0;
        for (int x = 0; x < 16; x++)
            for (int y = -32; y < -16; y++)
                for (int z = 0; z < 16; z++) {
                    var biome = expected(x, y, z, edited);
                    if (seed) world.setBiome(x, y, z, biome);
                    if (!world.getBiome(x, y, z).equals(biome)) failures++;
                }
        if (failures != 0) throw new IllegalStateException("Biome mismatches " + failures);
    }

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            try {
                var phase = Files.readString(Path.of("biome-phase"));
                var world = Bukkit.getWorld("synthetic-world");
                world.getChunkAt(0, 0).addPluginChunkTicket(this);
                boolean write = phase.equals("WRITE");
                inspect(world, phase.equals("RESTORE"), write);
                if (phase.equals("FINAL")) {
                    getLogger().info("EC_CELL_FINAL");
                    return;
                }
                try (var edit = WorldEdit.getInstance().newEditSession(BukkitAdapter.adapt(world))) {
                    if (!edit.setBiome(BlockVector3.at(15,-17,15), write ? BiomeTypes.DESERT : BiomeTypes.PLAINS))
                        throw new IllegalStateException("Biome change rejected");
                }
                Bukkit.getScheduler().runTaskLater(this, () -> {
                    inspect(world, write, false);
                    getLogger().info("EC_CELL_" + phase);
                }, 70L);
            } catch (Exception error) {
                throw new IllegalStateException(error);
            }
        }, 40L);
    }
}
