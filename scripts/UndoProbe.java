import com.sk89q.worldedit.WorldEdit;
import com.sk89q.worldedit.bukkit.BukkitAdapter;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.world.block.BlockTypes;
import org.bukkit.Bukkit;
import dev.ethercraft.nms.EtherNms;
import static java.lang.invoke.MethodType.methodType;
import org.bukkit.Material;
import org.bukkit.plugin.java.JavaPlugin;

public final class UndoProbe extends JavaPlugin {
    private void verify(org.bukkit.World world, Material expected, String phase) {
        try {
            var api = new EtherNms(Bukkit.getMinecraftVersion(), getClass().getClassLoader());
            var level = api.type("net.minecraft.server.level.ServerLevel");
            var pos = api.type("net.minecraft.core.BlockPos");
            var state = api.type("net.minecraft.world.level.block.state.BlockState");
            var handle = api.virtual(world.getClass().getName(), "getHandle", methodType(level)).invoke(world);
            var pack = api.staticMethod(pos.getName(), "asLong", methodType(long.class, int.class, int.class, int.class));
            var unpack = api.staticMethod(pos.getName(), "of", methodType(pos, long.class));
            var read = api.virtual(level.getName(), "getBlockState", methodType(state, pos));
            var air = api.virtual(state.getName(), "isAir", methodType(boolean.class));
            int top = world.getMaxHeight();
            for (int x = 12; x < 20; x++)
                for (int z = 12; z < 20; z++)
                    for (int y = top - 10; y < top - 2; y++) {
                        long key = (long) pack.invoke(x, y, z);
                        boolean empty = (boolean) air.invoke(read.invoke(handle, unpack.invoke(key)));
                        if (empty != expected.isAir() || world.getBlockAt(x, y, z).getType() != expected)
                            throw new IllegalStateException("Mismatch at " + x + "," + y + "," + z);
                    }
            getLogger().info("EC_UNDO_" + phase + "_512");
        } catch (Throwable error) {
            throw new IllegalStateException("EtherNMS verification failed", error);
        }
    }

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var world = Bukkit.getWorld("synthetic-world");
            var target = BukkitAdapter.adapt(world);
            verify(world, Material.AIR, "INITIAL");
            var we = WorldEdit.getInstance();
            var edit = we.newEditSessionBuilder().world(target).fastMode(false).changeSet(false, null).build();
            try (edit) {
                for (int x = 12; x < 20; x++)
                    for (int z = 12; z < 20; z++)
                        for (int y = world.getMaxHeight() - 10; y < world.getMaxHeight() - 2; y++)
                            edit.setBlock(BlockVector3.at(x, y, z), BlockTypes.GOLD_BLOCK.getDefaultState());
            } catch (Exception ex) {
                throw new IllegalStateException(ex);
            }
            Bukkit.getScheduler().runTaskLater(this, () -> {
                verify(world, Material.GOLD_BLOCK, "GOLD");
                try (var destination = we.newEditSession(target)) {
                    edit.undo(destination);
                }
                Bukkit.getScheduler().runTaskLater(this, () -> {
                    verify(world, Material.AIR, "AIR");
                }, 40L);
            }, 40L);
        }, 40L);
    }
}
