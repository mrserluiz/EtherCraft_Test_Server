package dev.ethercraft.nms;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.invoke.MethodHandle;
import java.util.Objects;

/** Exact-version, fail-closed linkage for explicitly migrated consumers. */
public final class EtherNms {
    public static final String TARGET = "26.4.1";
    private final ClassLoader loader;
    public EtherNms(String minecraftVersion, ClassLoader loader) {
        if (!TARGET.equals(minecraftVersion))
            throw new UnsupportedOperationException("Unsupported Minecraft: " + minecraftVersion);
        this.loader = Objects.requireNonNull(loader);
    }
    public Class<?> type(String binaryName) throws ClassNotFoundException {
        return Class.forName(binaryName, false, loader);
    }
    public MethodHandle virtual(String owner, String name, MethodType signature)
            throws ReflectiveOperationException {
        return MethodHandles.publicLookup().findVirtual(type(owner), name, signature);
    }
    public MethodHandle staticMethod(String owner, String name, MethodType signature)
            throws ReflectiveOperationException {
        return MethodHandles.publicLookup().findStatic(type(owner), name, signature);
    }
}
