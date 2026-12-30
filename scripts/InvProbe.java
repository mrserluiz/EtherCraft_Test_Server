import com.janboerman.invsee.spigot.api.InvseePlusPlus;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import org.bukkit.Material;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;

public final class InvProbe extends JavaPlugin {
    public void onEnable() {
        getServer().getScheduler().runTaskLater(this, this::probe, 40L);
    }

    private void probe() {
        var api = ((InvseePlusPlus) getServer().getPluginManager().getPlugin("InvSeePlusPlus")).getApi();
        var id = UUID.fromString("00000000-0000-4000-8000-000000000715");
        api.mainSpectatorInventory(id, "ECFixture715").thenAccept(response ->
            getServer().getScheduler().runTask(this, () -> {
                var inv = response.getInventory();
                var expected = new ItemStack(Material.EMERALD, 7);
                String phase;
                try {
                    phase = Files.readString(Path.of("phase.txt"));
                } catch (java.io.IOException ex) {
                    throw new IllegalStateException(ex);
                }
                if (phase.equals("WRITE")) {
                    if (inv.getItem(4) != null && !inv.getItem(4).getType().isAir())
                        throw new IllegalStateException("Expected empty slot");
                    inv.setItem(4, expected);
                    api.saveInventory(inv).thenAccept(result -> {
                        getLogger().info(result.isSaved() ? "EC_INV_WRITE" : "SAVE_FAILED");
                    }).exceptionally(this::failure);
                } else if (expected.equals(inv.getItem(4))) {
                    getLogger().info("EC_INV_READ");
                } else {
                    throw new IllegalStateException("Missing emeralds");
                }
            })).exceptionally(this::failure);
    }

    private Void failure(Throwable error) {
        getLogger().severe(error.toString());
        return null;
    }
}
