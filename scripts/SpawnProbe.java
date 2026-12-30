import com.earth2me.essentials.spawn.EssentialsSpawn;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.plugin.java.JavaPlugin;

public final class SpawnProbe extends JavaPlugin {
    private void check(Location expected, Location actual) {
        if (actual == null || !expected.equals(actual))
            throw new IllegalStateException("Spawn world, position or orientation mismatch");
    }

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var spawn = (EssentialsSpawn) Bukkit.getPluginManager().getPlugin("EssentialsSpawn");
            var world = Bukkit.getWorld("synthetic-world");
            if (world == null || spawn == null) throw new IllegalStateException("Missing dependency");
            var first = new Location(world, 8.5, 98, -3.5, 90, -15);
            var second = new Location(world, -7.5, 112, 5.5, 45, 20);
            var restart = new java.io.File("verify-restart").exists();
            if (!restart) {
                spawn.setSpawn(first, "Default");
                spawn.setSpawn(second, "ECGroup");
            }
            check(first, spawn.getSpawn("default"));
            check(first, spawn.getSpawn("unknownGroup"));
            check(second, spawn.getSpawn("ECGROUP"));
            getLogger().info(restart ? "EC_SPAWN_READ" : "EC_SPAWN_WRITE");
        }, 40L);
    }
}
