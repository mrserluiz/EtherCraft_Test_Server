import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.world.block.BlockTypes;
import com.sk89q.worldguard.WorldGuard;
import com.sk89q.worldguard.protection.flags.Flags;
import com.sk89q.worldguard.protection.flags.StateFlag;
import com.sk89q.worldguard.protection.regions.ProtectedCuboidRegion;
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
            var manager = WorldGuard.getInstance().getPlatform().getRegionContainer().get(BukkitAdapter.adapt(world));
            if (manager == null) throw new IllegalStateException("Region manager unavailable");
            String id = "ec_testlab";
            try {
                if (!restore) {
                    if (manager.hasRegion(id)) throw new IllegalStateException("Unexpected region");
                    var region = new ProtectedCuboidRegion(id, pos.add(10, 0, 10), pos.add(20, 0, 20));
                    region.setFlag(Flags.BUILD, StateFlag.State.DENY);
                    manager.addRegion(region);
                    manager.save();
                }
                var loaded = manager.getRegion(id);
                if (loaded == null || loaded.getFlag(Flags.BUILD) != StateFlag.State.DENY ||
                        !loaded.contains(pos.add(10, 0, 10)) || !loaded.contains(pos.add(20, 0, 20)) ||
                        loaded.contains(pos.add(21, 0, 20)) || loaded.contains(pos))
                    throw new IllegalStateException("Region or flag mismatch");
                if (restore) {
                    manager.removeRegion(id);
                    manager.save();
                    if (manager.hasRegion(id)) throw new IllegalStateException("Region not removed");
                }
                getLogger().info(restore ? "EC_WG_PERSIST_RESTORE" : "EC_WG_WRITE");
            } catch (Exception failure) {
                throw new IllegalStateException(failure);
            }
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
