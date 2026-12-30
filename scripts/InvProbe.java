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
        String phase;
        try {
            phase = Files.readString(Path.of("phase.txt"));
        } catch (java.io.IOException ex) {
            throw new IllegalStateException(ex);
        }
        if (!phase.equals("ENDER")) {
            api.mainSpectatorInventory(id, "ECFixture715").thenAccept(response ->
                getServer().getScheduler().runTask(this, () -> {
                    var inv = response.getInventory();
                    if (checkSlot(inv, new ItemStack(Material.EMERALD, 7), phase, "MAIN")) {
                        api.saveInventory(inv).thenAccept(result ->
                            getLogger().info(result.isSaved() ? "EC_MAIN_WRITE" : "SAVE_FAILED")
                        ).exceptionally(this::failure);
                    }
                })).exceptionally(this::failure);
        }
        if (!phase.equals("MAIN")) {
            api.enderSpectatorInventory(id, "ECFixture715").thenAccept(response ->
                getServer().getScheduler().runTask(this, () -> {
                    var inv = response.getInventory();
                    if (checkSlot(inv, new ItemStack(Material.DIAMOND, 3), phase, "ENDER")) {
                        api.saveEnderChest(inv).thenAccept(result ->
                            getLogger().info(result.isSaved() ? "EC_ENDER_WRITE" : "SAVE_FAILED")
                        ).exceptionally(this::failure);
                    }
                })).exceptionally(this::failure);
        }
    }

    private boolean checkSlot(org.bukkit.inventory.Inventory inv, ItemStack expected,
                              String phase, String target) {
        var actual = inv.getItem(4);
        if (phase.equals(target)) {
            if (actual != null && !actual.getType().isAir())
                throw new IllegalStateException("Expected empty slot in " + target);
            inv.setItem(4, expected);
            return true;
        }
        if (!expected.equals(actual))
            throw new IllegalStateException("Unexpected item in " + target);
        getLogger().info("EC_" + target + "_READ");
        return false;
    }

    private Void failure(Throwable error) {
        getLogger().severe(error.toString());
        return null;
    }
}
