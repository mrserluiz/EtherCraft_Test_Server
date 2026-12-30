from pathlib import Path
import shutil

def edit(file, old, new):
    path = Path(file)
    text = path.read_text()
    assert text.count(old) == 1, (file, old)
    path.write_text(text.replace(old, new))

dst = Path("nms/v26_R4")
shutil.copytree("nms/v26_R2", dst)
for p in list(dst.rglob("*.kt")):
    dest = Path(str(p).replace("v26_R2", "v26_R4"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(p.read_text().replace("v26_R2", "v26_R4").replace("V26_R2","V26_R4"))
    assert dest != p
    p.unlink()
edit(dst/"build.gradle.kts", "26.2.build.+", "26.4.1.build.93-beta")
for file in ("settings.gradle.kts", "bootstrap/bukkit/build.gradle.kts"):
    line, = [x for x in Path(file).read_text().splitlines() if "nms:v26_R2" in x]
    edit(file, line, line+"\n"+line.replace("v26_R2","v26_R4"))
api = Path("api/src/main/java/kr/toxicity/hud/api/version/MinecraftVersion.java")
edit(api, "LATEST = V26_3;", "V26_4_1 = new MinecraftVersion(26, 4, 1);\n    public static final MinecraftVersion LATEST = V26_4_1;")
edit("api/bukkit-api/src/main/java/kr/toxicity/hud/api/bukkit/nms/NMSVersion.java", "V26_R2(97)", "V26_R2(97), V26_R4(104)")
edit(next(Path("bootstrap/bukkit").rglob("BukkitBootstrapImpl.kt")), "MinecraftVersion.V26_2,", "MinecraftVersion.V26_4_1 -> kr.toxicity.hud.nms.v26_R4.NMSImpl()\n            MinecraftVersion.V26_2,")

impl = next(dst.rglob("NMSImpl.kt"))
edit(impl, "readNbt(NbtAccounter.unlimitedHeap())", 'requireNotNull(readNbt(NbtAccounter.unlimitedHeap())) { "Missing component NBT" }')

# Paper invokes COMMANDS for initial registration and resource reloads.
edit(impl, "import net.minecraft.commands.CommandSourceStack",
     "import io.papermc.paper.command.brigadier.CommandSourceStack")
source = impl.read_text()
start = source.index("    override fun registerCommand(")
end = source.index("    override fun getFoliaAdaptedEntity", start)
impl.write_text(source[:start] + """
    private var lifecycleRegistered = false

    override fun registerCommand(module: CommandModule<BetterCommandSource>) {
        if (lifecycleRegistered) return
        val bootstrap = BetterHudAPI.inst().bootstrap()
        val plugin = bootstrap as Plugin
        plugin.lifecycleManager.registerEventHandler(io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents.COMMANDS) { event ->
            module.build { s: CommandSourceStack ->
                when (val sender = s.sender) {
                    is ConsoleCommandSender -> bootstrap.consoleSource()
                    is Player -> BetterHudAPI.inst().playerManager.getHudPlayer(sender.uniqueId)
                    else -> null
                }
            }.forEach { builder ->
                val node = builder.build()
                event.registrar().register(node)
                plugin.logger.info("EC_HUD_COMMAND " + node.name)
            }
        }
        lifecycleRegistered = true
    }

    override fun handleReloadCommand(module: CommandModule<BetterCommandSource>) {
        registerCommand(module)
    }

""" + source[end:])
