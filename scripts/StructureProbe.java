import com.magmaguy.betterstructures.worldedit.Schematic;
import com.sk89q.worldedit.extent.clipboard.BlockArrayClipboard;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.regions.CuboidRegion;
import com.sk89q.worldedit.world.block.BlockTypes;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

public final class StructureProbe extends JavaPlugin {
    private static final String NAME = "ec_structure_fixture";

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, this::start, 60L);
    }

    private void start() {
        World world = new WorldCreator(NAME).seed(715).createWorld();
        if (world == null || world.equals(Bukkit.getWorlds().getFirst()))
            throw new IllegalStateException("Missing secondary world");
        if (new java.io.File("read-structure").exists()) {
            check(world, "READ");
            return;
        }
        var zero = BlockVector3.at(0,0,0);
        var clip = new BlockArrayClipboard(new CuboidRegion(zero, BlockVector3.at(3,1,3)));
        try {
            for (int x=0; x<4; x++) for (int z=0; z<4; z++) {
                clip.setBlock(BlockVector3.at(x,0,z), BlockTypes.GOLD_BLOCK.getDefaultState());
                clip.setBlock(BlockVector3.at(x,1,z), (x==z ? BlockTypes.BARRIER : BlockTypes.GLASS).getDefaultState());
                world.getBlockAt(14+x,300,14+z).setType(Material.AIR, false);
                world.getBlockAt(14+x,301,14+z).setType(Material.IRON_BLOCK, false);
            }
        } catch (Exception e) { throw new IllegalStateException(e); }
        world.getBlockAt(13,300,14).setType(Material.DIAMOND_BLOCK, false);
        getLogger().info("EC_STRUCTURE_QUEUE");
        Schematic.pasteSchematic(clip, new Location(world,14,300,14), new Vector(), b -> Material.STONE,
            () -> Bukkit.getScheduler().runTaskLater(this, () -> {
                getLogger().info("EC_STRUCTURE_CALLBACK");
                check(world, "WRITE");
            }, 40L));
    }

    private void check(World world, String phase) {
        for (int x=0; x<4; x++) for (int z=0; z<4; z++) {
            if (world.getBlockAt(14+x,300,14+z).getType()!=Material.GOLD_BLOCK ||
                world.getBlockAt(14+x,301,14+z).getType()!=(x==z ? Material.IRON_BLOCK : Material.GLASS))
                throw new IllegalStateException("Structure mismatch at " + x + "," + z);
        }
        if (world.getBlockAt(13,300,14).getType()!=Material.DIAMOND_BLOCK)
            throw new IllegalStateException("Outside changed");
        if (!Bukkit.unloadWorld(world,true) || Bukkit.getWorld(NAME)!=null)
            throw new IllegalStateException("Unload failed");
        getLogger().info("EC_STRUCTURE_" + phase + "_UNLOADED");
    }
}
