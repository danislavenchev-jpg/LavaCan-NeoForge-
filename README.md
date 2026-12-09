# CaptureToMob — NeoForge 1.21.1

Standalone port for Minecraft 1.21.1 / NeoForge 21.1.267 / Java 21. No Library Ferret dependency.

## Behavior

- Cook a normal chicken egg in a furnace (200 ticks) or campfire (600 ticks) to obtain a dark Capture Egg.
- Throw it at a mob: a successful hit captures immediately, without weakening the mob and without a random chance roll.
- Captured entity data is stored in the matching registered spawn egg through the 1.21.1 `minecraft:entity_data` component.
- Only entity types with a registered `SpawnEggItem` are supported. Unsupported mobs are left alone and the Capture Egg is returned.
- Players and non-mob entities are not captured.
- The original mob is removed only after the captured spawn egg item is successfully added to the world.

## Build

GitHub Actions runs `gradle --no-daemon clean build` on each push to `main` and uploads the JAR as an artifact named `CaptureToMob-NeoForge-1.21.1`.

The project targets Java 21, NeoForge 21.1.267, and Minecraft 1.21.1.