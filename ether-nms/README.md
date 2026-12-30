# EtherNMS — experimental 0.1
Exact Minecraft target: Paper 26.4.1. Java 25.
This is an opt-in linkage foundation, not a replacement for Minecraft classes or a universal compatibility shim.
Consumers must explicitly integrate it. No class injection, fake version, private access bypass, or fallback to older adapters.
Next: inventory actual Paper 93 runtime signatures, typed capabilities for commands, packets, entities, registries and world access; test each capability against real target before exposing it. FAWE retains its dedicated native adapter; BetterHud retains its own version-specific rendering implementation. No production deployment or modified third-party JAR publication.
