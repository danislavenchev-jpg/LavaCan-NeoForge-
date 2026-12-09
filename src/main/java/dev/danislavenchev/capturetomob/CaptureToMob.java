package dev.danislavenchev.capturetomob;

import dev.danislavenchev.capturetomob.registry.ModEntities;
import dev.danislavenchev.capturetomob.registry.ModItems;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

@Mod(CaptureToMob.MOD_ID)
public final class CaptureToMob {
    public static final String MOD_ID = "capturetomob";

    public CaptureToMob(IEventBus modEventBus) {
        ModItems.ITEMS.register(modEventBus);
        ModEntities.ENTITY_TYPES.register(modEventBus);
    }
}