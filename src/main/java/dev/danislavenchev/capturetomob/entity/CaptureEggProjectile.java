package dev.danislavenchev.capturetomob.entity;

import dev.danislavenchev.capturetomob.registry.ModEntities;
import dev.danislavenchev.capturetomob.registry.ModItems;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.breeze.Breeze;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileDeflection;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

public final class CaptureEggProjectile extends ThrowableItemProjectile {
    public CaptureEggProjectile(EntityType<? extends CaptureEggProjectile> type, Level level) {
        super(type, level);
    }

    public CaptureEggProjectile(Level level, LivingEntity owner) {
        super(ModEntities.CAPTURE_EGG.get(), owner, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModItems.CAPTURE_EGG.get();
    }

    /**
     * Breezes deflect incoming projectiles. For this capture projectile only,
     * process the hit normally instead of applying the Breeze's deflection.
     * Calling onHit here is important: skipping the parent method also skips
     * its normal hit callback.
     */
    @Override
    protected ProjectileDeflection hitTargetOrDeflectSelf(HitResult hitResult) {
        if (hitResult instanceof EntityHitResult entityHit
                && entityHit.getEntity() instanceof Breeze) {
            this.onHit(hitResult);
            return ProjectileDeflection.NONE;
        }
        return super.hitTargetOrDeflectSelf(hitResult);
    }

    @Override
    protected void onHitEntity(EntityHitResult hitResult) {
        super.onHitEntity(hitResult);
        if (level().isClientSide) {
            return;
        }

        Entity target = hitResult.getEntity();
        ItemStack capturedEgg = makeCapturedSpawnEgg(target);

        // Only remove the mob after its spawn egg has successfully been added to the world.
        if (capturedEgg != null && dropAtTarget(target, capturedEgg)) {
            target.discard();
        } else {
            // Unsupported targets (or a failed item spawn) are not removed.
            dropAtTarget(target, new ItemStack(ModItems.CAPTURE_EGG.get()));
        }

        level().broadcastEntityEvent(this, (byte) 3);
        discard();
    }

    @Override
    protected void onHitBlock(BlockHitResult hitResult) {
        super.onHitBlock(hitResult);
        if (!level().isClientSide) {
            level().broadcastEntityEvent(this, (byte) 3);
            discard();
        }
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == 3) {
            for (int i = 0; i < 8; i++) {
                double dx = (random.nextDouble() - 0.5D) * 0.08D;
                double dy = (random.nextDouble() - 0.5D) * 0.08D;
                double dz = (random.nextDouble() - 0.5D) * 0.08D;
                level().addParticle(
                        new ItemParticleOption(ParticleTypes.ITEM, getItem()),
                        getX(), getY(), getZ(), dx, dy, dz
                );
            }
        } else {
            super.handleEntityEvent(id);
        }
    }

    private ItemStack makeCapturedSpawnEgg(Entity target) {
        if (!(target instanceof Mob) || target instanceof Player || !target.isAlive()) {
            return null;
        }

        SpawnEggItem spawnEgg = SpawnEggItem.byId(target.getType());
        if (spawnEgg == null) {
            return null;
        }

        CompoundTag entityData = new CompoundTag();
        target.saveWithoutId(entityData);

        // The 1.21.1 minecraft:entity_data component requires the entity registry id.
        entityData.putString("id", BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString());

        entityData.remove("Pos");
        entityData.remove("Motion");
        entityData.remove("Rotation");
        entityData.remove("UUID");
        entityData.remove("UUIDMost");
        entityData.remove("UUIDLeast");

        ItemStack spawnEggStack = new ItemStack(spawnEgg);
        spawnEggStack.set(DataComponents.ENTITY_DATA, CustomData.of(entityData));
        return spawnEggStack;
    }

    private boolean dropAtTarget(Entity target, ItemStack stack) {
        ItemEntity itemEntity = new ItemEntity(
                level(), target.getX(), target.getY() + 0.1D, target.getZ(), stack
        );
        itemEntity.setDefaultPickUpDelay();
        return level().addFreshEntity(itemEntity);
    }
}
