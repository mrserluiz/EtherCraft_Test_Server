import com.dre.brewery.api.BreweryApi;
import org.bukkit.Bukkit;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Files;
import java.nio.file.Path;

public final class BrewProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            try {
                var recipe = BreweryApi.getRecipeMatch("ECProbeApple");
                if (recipe == null || !recipe.isValid()) throw new IllegalStateException("Recipe missing");
                var file = Path.of("ec-apple.bin");
                boolean reading = Files.exists(file);
                var item = reading ? ItemStack.deserializeBytes(Files.readAllBytes(file))
                                   : BreweryApi.createBrewItem(recipe, 8);
                if (!BreweryApi.isBrew(item) || !"ECProbeApple".equals(BreweryApi.getRecipeName(item))
                        || BreweryApi.getBrew(item).getQuality() != 8)
                    throw new IllegalStateException("Recipe or quality mismatch");
                if (!reading) Files.write(file, item.serializeAsBytes());
                getLogger().info(reading ? "EC_APPLE_READ" : "EC_APPLE_WRITE");
            } catch (Exception ex) {
                throw new IllegalStateException(ex);
            }
        }, 60L);
    }
}
