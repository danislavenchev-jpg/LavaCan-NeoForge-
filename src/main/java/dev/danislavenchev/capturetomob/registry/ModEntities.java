package dev.danislavenchev.capturetomob.registry;

import dev.danislavenchev.capturetomob.CaptureToMob;
import dev.danislavenchev.capturetomob.entity.CaptureEggProjectile;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public final class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, CaptureToMob.MOD_ID);

    public static final Supplier<EntityType<CaptureEggProjectile>> CAPTURE_EGG = ENTITY_TYPES.register(
            "capture_egg",
            () -> EntityType.Builder.<CaptureEggProjectile>of(CaptureEggProjectile::new, MobCategory.MISC)
                    .sized(0.25F, 0.25F)
                    .clientTrackingRange(4)
                    .updateInterval(10)
                    .build("capturetomob:capture_egg")
    );

    private ModEntities() {
    }
}