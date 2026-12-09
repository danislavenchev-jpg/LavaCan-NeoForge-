package dev.danislavenchev.capturetomob.registry;

import dev.danislavenchev.capturetomob.CaptureToMob;
import dev.danislavenchev.capturetomob.item.CaptureEggItem;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.Item;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, CaptureToMob.MOD_ID);

    public static final Supplier<Item> CAPTURE_EGG = ITEMS.register(
            "capture_egg_item",
            () -> new CaptureEggItem(new Item.Properties().stacksTo(16))
    );

    private ModItems() {
    }
}