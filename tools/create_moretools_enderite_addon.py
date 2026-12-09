from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "moretools-enderite-addon"

TEXT_FILES = {
    "settings.gradle": r'''pluginManagement {
    repositories {
        gradlePluginPortal()
        maven { url = "https://maven.neoforged.net/releases" }
    }
}

dependencyResolutionManagement {
    repositories {
        mavenCentral()
        maven { url = "https://maven.neoforged.net/releases" }
    }
}

rootProject.name = "moretools-enderite-addon"
''',
    "build.gradle": r'''plugins {
    id "java-library"
    id "net.neoforged.moddev" version "2.0.150"
}

group = "dev.danislavenchev"
version = "1.0.0"

base {
    archivesName = "MoreTools-Enderite-Compat-1.21.1"
}

java {
    toolchain.languageVersion = JavaLanguageVersion.of(21)
}

neoForge {
    version = "21.1.267"
}

tasks.withType(JavaCompile).configureEach {
    options.encoding = "UTF-8"
}
''',
    "gradle.properties": r'''org.gradle.jvmargs=-Xmx2G -XX:MaxMetaspaceSize=1G
org.gradle.daemon=false
''',
    "src/main/resources/META-INF/neoforge.mods.toml": r'''modLoader="javafml"
loaderVersion="[4,)"
license="MIT"

[[mods]]
modId="moretoolsenderitecompat"
version="1.0.0"
displayName="More Tools Enderite Compatibility"
authors="OpenAI"
description='''
Adds Enderite-tier Hammer, Excavator, Saw and Vein Hammer to More Tools.
Requires More Tools 1.7.4 NeoForge and Enderite Mod 1.6.3.
'''

[[dependencies.moretoolsenderitecompat]]
modId="neoforge"
type="required"
versionRange="[21.1.267,)"
ordering="NONE"
side="BOTH"

[[dependencies.moretoolsenderitecompat]]
modId="minecraft"
type="required"
versionRange="[1.21.1]"
ordering="NONE"
side="BOTH"

[[dependencies.moretoolsenderitecompat]]
modId="moretools"
type="required"
versionRange="[1.7.4,)"
ordering="AFTER"
side="BOTH"

[[dependencies.moretoolsenderitecompat]]
modId="enderitemod"
type="required"
versionRange="[1.6.3,)"
ordering="AFTER"
side="BOTH"
''',
    "src/main/java/dev/danislavenchev/moretoolsenderite/MoreToolsEnderiteCompat.java": r'''package dev.danislavenchev.moretoolsenderite;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Tier;
import net.minecraft.core.registries.Registries;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;

@Mod(MoreToolsEnderiteCompat.MOD_ID)
public final class MoreToolsEnderiteCompat {
    public static final String MOD_ID = "moretoolsenderitecompat";

    // Register these entries in More Tools' namespace. Their ids are
    // moretools:enderite_hammer, moretools:enderite_excavator, etc.
    private static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(Registries.ITEM, "moretools");

    private static final DeferredHolder<Item, Item> ENDERITE_HAMMER =
            ITEMS.register("enderite_hammer", () -> createMoreToolsItem("HammerToolItem", false));

    private static final DeferredHolder<Item, Item> ENDERITE_EXCAVATOR =
            ITEMS.register("enderite_excavator", () -> createMoreToolsItem("ExcavatorToolItem", false));

    private static final DeferredHolder<Item, Item> ENDERITE_SAW =
            ITEMS.register("enderite_saw", () -> createMoreToolsItem("SawToolItem", false));

    private static final DeferredHolder<Item, Item> ENDERITE_VEIN_HAMMER =
            ITEMS.register("enderite_vein_hammer", () -> createMoreToolsItem("VeinHammerToolItem", true));

    public MoreToolsEnderiteCompat(IEventBus modEventBus) {
        ITEMS.register(modEventBus);
        modEventBus.addListener(this::addToMoreToolsCreativeTab);
    }

    private static Item createMoreToolsItem(String toolClassName, boolean veinHammer) {
        try {
            // Resolve Enderite's actual Tier at item construction time.
            Class<?> materialClass = Class.forName(
                    "net.enderitemc.enderitemod.materials.EnderiteMaterial");
            Field enderiteField = materialClass.getField("ENDERITE");
            Tier enderiteMaterial = (Tier) enderiteField.get(null);

            // Match More Tools' normal tier behavior, including its durability
            // multiplier for tools that mine multiple blocks per use.
            Class<?> moreToolsTierClass = Class.forName(
                    "pw.smto.moretools.item.MoreToolsTier");
            Constructor<?> tierConstructor = moreToolsTierClass.getConstructor(Tier.class);
            Tier moreToolsTier = (Tier) tierConstructor.newInstance(enderiteMaterial);

            Class<?> toolClass = Class.forName(
                    "pw.smto.moretools.item." + toolClassName);

            Object created;
            if (veinHammer) {
                Constructor<?> constructor = toolClass.getConstructor(Tier.class, int.class);
                // Netherite Vein Hammer uses range 8; Enderite is the next tier.
                created = constructor.newInstance(moreToolsTier, 10);
            } else {
                Constructor<?> constructor = toolClass.getConstructor(Tier.class);
                created = constructor.newInstance(moreToolsTier);
            }

            return (Item) created;
        } catch (ClassNotFoundException | NoSuchFieldException | NoSuchMethodException
                 | IllegalAccessException | InstantiationException | InvocationTargetException ex) {
            throw new IllegalStateException(
                    "Could not create Enderite " + toolClassName
                            + ". Check that More Tools 1.7.4 and Enderite Mod 1.6.3 are installed.",
                    ex);
        }
    }

    private void addToMoreToolsCreativeTab(BuildCreativeModeTabContentsEvent event) {
        ResourceLocation moreToolsTab = ResourceLocation.fromNamespaceAndPath("moretools", "items");
        if (!event.getTabKey().location().equals(moreToolsTab)) {
            return;
        }

        event.accept(ENDERITE_HAMMER.get());
        event.accept(ENDERITE_EXCAVATOR.get());
        event.accept(ENDERITE_SAW.get());
        event.accept(ENDERITE_VEIN_HAMMER.get());
    }
}
''',
    "src/main/resources/assets/moretools/models/item/enderite_hammer.json": r'''{
  "parent": "item/handheld",
  "textures": {
    "layer0": "moretools:item/mt_enderite_hammer"
  }
}
''',
    "src/main/resources/assets/moretools/models/item/enderite_vein_hammer.json": r'''{
  "parent": "item/handheld",
  "textures": {
    "layer0": "moretools:item/mt_enderite_vein_hammer"
  }
}
''',
    "src/main/resources/assets/moretools/models/item/enderite_excavator.json": r'''{
  "parent": "item/handheld",
  "textures": {
    "layer0": "moretools:item/mt_enderite_excavator"
  }
}
''',
    "src/main/resources/assets/moretools/models/item/enderite_saw.json": r'''{
  "parent": "item/handheld",
  "textures": {
    "layer0": "moretools:item/mt_enderite_saw"
  }
}
''',
    "src/main/resources/assets/moretoolsenderitecompat/lang/en_us.json": r'''{
  "item.moretools.enderite_hammer": "Enderite Hammer",
  "item.moretools.enderite_vein_hammer": "Enderite Vein Hammer",
  "item.moretools.enderite_excavator": "Enderite Excavator",
  "item.moretools.enderite_saw": "Enderite Saw"
}
''',
    "src/main/resources/assets/moretoolsenderitecompat/lang/bg_bg.json": r'''{
  "item.moretools.enderite_hammer": "Ендеритен чук",
  "item.moretools.enderite_vein_hammer": "Ендеритен чук за жили",
  "item.moretools.enderite_excavator": "Ендеритен копач",
  "item.moretools.enderite_saw": "Ендеритен трион"
}
''',
    "src/main/resources/data/moretools/recipe/item_enderite_hammer.json": r'''{
  "type": "minecraft:smithing_transform",
  "template": { "item": "enderitemod:enderite_upgrade_smithing_template" },
  "base": { "item": "moretools:netherite_hammer" },
  "addition": { "item": "enderitemod:enderite_ingot" },
  "result": { "id": "moretools:enderite_hammer", "count": 1 }
}
''',
    "src/main/resources/data/moretools/recipe/item_enderite_vein_hammer.json": r'''{
  "type": "minecraft:smithing_transform",
  "template": { "item": "enderitemod:enderite_upgrade_smithing_template" },
  "base": { "item": "moretools:netherite_vein_hammer" },
  "addition": { "item": "enderitemod:enderite_ingot" },
  "result": { "id": "moretools:enderite_vein_hammer", "count": 1 }
}
''',
    "src/main/resources/data/moretools/recipe/item_enderite_excavator.json": r'''{
  "type": "minecraft:smithing_transform",
  "template": { "item": "enderitemod:enderite_upgrade_smithing_template" },
  "base": { "item": "moretools:netherite_excavator" },
  "addition": { "item": "enderitemod:enderite_ingot" },
  "result": { "id": "moretools:enderite_excavator", "count": 1 }
}
''',
    "src/main/resources/data/moretools/recipe/item_enderite_saw.json": r'''{
  "type": "minecraft:smithing_transform",
  "template": { "item": "enderitemod:enderite_upgrade_smithing_template" },
  "base": { "item": "moretools:netherite_saw" },
  "addition": { "item": "enderitemod:enderite_ingot" },
  "result": { "id": "moretools:enderite_saw", "count": 1 }
}
''',
    "src/main/resources/data/moretools/tags/item/hammers.json": r'''{
  "replace": false,
  "values": ["moretools:enderite_hammer"]
}
''',
    "src/main/resources/data/moretools/tags/item/vein_hammers.json": r'''{
  "replace": false,
  "values": ["moretools:enderite_vein_hammer"]
}
''',
    "src/main/resources/data/moretools/tags/item/excavators.json": r'''{
  "replace": false,
  "values": ["moretools:enderite_excavator"]
}
''',
    "src/main/resources/data/moretools/tags/item/saws.json": r'''{
  "replace": false,
  "values": ["moretools:enderite_saw"]
}
''',
    "src/main/resources/data/moretools/tags/block/vein_hammer_applicable.json": r'''{
  "replace": false,
  "values": ["enderitemod:enderite_ore"]
}
'''
}

for relative, content in TEXT_FILES.items():
    destination = PROJECT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content.rstrip() + "\n", encoding="utf-8")

BINARY_FILES = {
    "src/main/resources/assets/moretools/textures/item/mt_enderite_hammer.png":
        "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAA2klEQVR42mNgGBKAVZD/P6sg/39scozEaDaoyWVgYGBguNAyGSLIy8Pw+9FTRgYGBgYmYjXfWbGZQcjCkEEmwpeB6fdv0lzAo6LAwCYiCBf7cOEaw8/nrwi7gIGBgeH3+4+MX+48gPN/vXnPoFeSxsAuKfafKANY5aT/y0T4Mny4cI3h15v3DCoRviSEvpz0f+kI3/8w29glxf6b9tbA+QQ1K2bGYChG5zPi0szBzcnw68MneGDhAkzYNCsnhRKlGcMFpNiM4QJWOen/Mt6OJGlmQA8cokKX2gAAjpVY5/xNbcoAAAAASUVORK5CYII=",
    "src/main/resources/assets/moretools/textures/item/mt_enderite_vein_hammer.png":
        "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABAElEQVR42mNgGGjAiE+SVZD/PzL/9/uPjEQbwCrI/9+gJpeBgYGB4c6KzQwMDAwMX+48gEjy8jD8fvSUkYGBgYGJWM0MDAwMQhaGDDIRvgxMv38T5wIYm0dFgYFNRBAu9+HCNYafz18xEgwDZMOELAwZGBgYGH69ec/AwMDA8O3Jc4afz18xMhHULCf9XybCl+HDhWtwzciAiZBmMSsjhmcbdjH8fP6K8duT5wwMDAwMKhG+hA1glZP+L+PtyPDm4Em4f9E147WZV1PlP7ukGEo6YJcU+2/aW4MhjqFZo6EApyJ0cUZ0zRzcnAy/PnxCcTY+wITuZ1I0YzgNr99oBQDDjF+aRJJQgwAAAABJRU5ErkJggg==",
    "src/main/resources/assets/moretools/textures/item/mt_enderite_excavator.png":
        "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAA3UlEQVR42mNgoBAwEquQVZD/PzL/9/uPjEQbwCrI/9+gJpeBgYGB4dGeIwy/3rxn+PbkOcPP568YGYnV/GjPEQYGBgaGX2/ew+W+PXnOwESuZjYRQQYGBgb8Bvx+/5HxQstkrJrlXGwIGwAz5N3V2xg2wwBBA1jlpP/LeDsyfHvyHK5ZzsWG4VLPLIafz18xEtSsmBnzn11S7D8DAwMDu6TYf9PeGjifoGbpCF8Mxeh8RlyaObg5GX59+ETQmUyUaEYxgFVO+j+rnPR/5aRQojXjDTCyALukGGUGkAMA9A5nPfydhPQAAAAASUVORK5CYII=",
    "src/main/resources/assets/moretools/textures/item/mt_enderite_saw.png":
        "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAhUlEQVR42mNgoBdgFeT/j02ciVjNBjW5OA0hqNm0t+a/oKn+f3FPh/+sctL/FTNj/lOkmV1S7D9ZmjUaCgZIM0XOlo7wJU4zsiGk2MyI1RA56f8c3JwMvz58Yvj5/BUjPgOYsGlWTgolSjOGC0ixGcMFrHLS/2W8HUnSjALYJcVIC21qAQB9ZmsnFh/fiQAAAABJRU5ErkJggg=="
}

for relative, encoded in BINARY_FILES.items():
    destination = PROJECT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(base64.b64decode(encoded))

print(f"Generated addon project at {PROJECT}")
print(f"Created {len(TEXT_FILES)} text files and {len(BINARY_FILES)} PNG textures")
