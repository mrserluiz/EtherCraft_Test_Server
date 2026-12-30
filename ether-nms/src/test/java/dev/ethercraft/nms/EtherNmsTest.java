package dev.ethercraft.nms;
import java.lang.invoke.MethodType;
public final class EtherNmsTest {
    public static void main(String[] args) throws Throwable {
        var nms = new EtherNms("26.4.1", EtherNmsTest.class.getClassLoader());
        if (!nms.virtual("java.lang.String", "length", MethodType.methodType(int.class)).invoke("abc").equals(3)) throw new AssertionError();
        try { new EtherNms("26.3", EtherNmsTest.class.getClassLoader()); throw new AssertionError(); }
        catch (UnsupportedOperationException expected) {}
        try { nms.type("missing.example.Class"); throw new AssertionError(); }
        catch (ClassNotFoundException expected) {}
        System.out.println("PASS linkage foundation; NOT Minecraft NMS compatibility");
    }
}
