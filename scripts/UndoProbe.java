import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.world.block.BlockTypes;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.plugin.java.JavaPlugin;

public final class UndoProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var world = Bukkit.getWorld("synthetic-world");
            var target = BukkitAdapter.adapt(world);
            var block = world.getBlockAt(0, world.getMaxHeight() - 3, 0);
            if (block.getType() != Material.AIR) throw new IllegalStateException("Expected air");
            var we = WorldEdit.getInstance();
            var edit = we.newEditSessionBuilder().world(target).fastMode(false).changeSet(false, null).build();
            try (edit) {
                edit.setBlock(BlockVector3.at(0, block.getY(), 0), BlockTypes.GOLD_BLOCK.getDefaultState());
            } catch (Exception ex) {
                throw new IllegalStateException(ex);
            }
            Bukkit.getScheduler().runTaskLater(this, () -> {
                if (block.getType() != Material.GOLD_BLOCK) throw new IllegalStateException("Missing gold");
                getLogger().info("EC_UNDO_GOLD");
                try (var destination = we.newEditSession(target)) {
                    edit.undo(destination);
                }
                Bukkit.getScheduler().runTaskLater(this, () -> {
                    if (block.getType() != Material.AIR) throw new IllegalStateException("Undo failed");
                    getLogger().info("EC_UNDO_AIR");
                }, 40L);
            }, 40L);
        }, 40L);
    }
}
