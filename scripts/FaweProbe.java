import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.world.block.BlockTypes;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.plugin.java.JavaPlugin;

public final class FaweProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var world = Bukkit.getWorld("synthetic-world");
            var block = world.getBlockAt(0, world.getMaxHeight() - 3, 0);
            boolean restore = new java.io.File("verify-restart").exists();
            if (block.getType() != (restore ? Material.GOLD_BLOCK : Material.AIR))
                throw new IllegalStateException("Unexpected initial block or failed persistence");
            var pos = BlockVector3.at(0, block.getY(), 0);
            try (var edit = WorldEdit.getInstance().newEditSession(BukkitAdapter.adapt(world))) {
                edit.setBlock(pos, (restore ? BlockTypes.AIR : BlockTypes.GOLD_BLOCK).getDefaultState());
            } catch (Exception failure) {
                throw new IllegalStateException(failure);
            }
            Bukkit.getScheduler().runTaskLater(this, () -> {
                if (block.getType() != (restore ? Material.AIR : Material.GOLD_BLOCK))
                    throw new IllegalStateException("Edit not applied");
                getLogger().info(restore ? "EC_FAWE_PERSIST_RESTORE" : "EC_FAWE_WRITE");
            }, 60L);
        }, 40L);
    }
}
