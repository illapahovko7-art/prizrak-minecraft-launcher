#!/usr/bin/env python3
"""Build original neon-cosmos Bedrock resource and behavior packs."""

import json
import math
import random
import struct
import sys
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

RP_UUID = "bb735461-01e3-48bd-92ba-4ec1cb4a8f51"
RP_MODULE_UUID = "29d7133e-eaa7-4af6-9cbd-890ef918469e"
BP_UUID = "69b53193-9cf7-4c98-bb22-741f2fdfde11"
BP_MODULE_UUID = "50f37bc1-2335-44bc-9fa3-8c82dc0a8912"
BP_SCRIPT_UUID = "f20cc9e1-83f8-49ba-81f1-e3ca93de2ea1"

BLOCK_PALETTES = {
    "stone": [(22, 27, 49, 255), (37, 43, 74, 255), (53, 65, 103, 255), (75, 111, 153, 255)],
    "cobblestone": [(19, 24, 43, 255), (35, 40, 69, 255), (51, 60, 91, 255), (81, 105, 145, 255)],
    "dirt": [(31, 24, 57, 255), (48, 34, 79, 255), (73, 48, 112, 255), (113, 73, 155, 255)],
    "grass": [(29, 136, 133, 255), (38, 171, 166, 255), (79, 204, 189, 255), (191, 255, 230, 255)],
    "wood": [(50, 30, 88, 255), (76, 43, 123, 255), (118, 62, 163, 255), (184, 112, 231, 255)],
    "sand": [(124, 92, 163, 255), (164, 119, 191, 255), (207, 159, 213, 255), (248, 217, 240, 255)],
    "gravel": [(35, 38, 68, 255), (54, 60, 97, 255), (82, 91, 135, 255), (130, 149, 187, 255)],
    "obsidian": [(12, 16, 36, 255), (29, 24, 66, 255), (58, 34, 112, 255), (54, 190, 213, 255)],
    "ore": [(28, 33, 55, 255), (43, 51, 78, 255), (88, 54, 158, 255), (47, 219, 218, 255)],
    "netherrack": [(68, 24, 75, 255), (109, 34, 103, 255), (159, 56, 127, 255), (249, 112, 204, 255)],
    "end_stone": [(73, 72, 115, 255), (105, 104, 156, 255), (147, 147, 193, 255), (208, 211, 235, 255)],
}

ORE_GEMS = {
    "coal_ore": 1, "iron_ore": 2, "gold_ore": 3, "diamond_ore": 4,
    "redstone_ore": 5, "lapis_ore": 6, "emerald_ore": 7,
    "deepslate_coal_ore": 1, "deepslate_iron_ore": 2, "deepslate_gold_ore": 3,
    "deepslate_diamond_ore": 4, "deepslate_redstone_ore": 5,
    "deepslate_lapis_ore": 6, "deepslate_emerald_ore": 7,
}
GEMS = [None, (132, 206, 229, 255), (192, 210, 221, 255), (255, 195, 83, 255),
        (48, 247, 226, 255), (255, 65, 128, 255), (88, 127, 255, 255),
        (73, 255, 163, 255)]
MATERIALS = {
    "wooden": (202, 132, 81, 255), "stone": (150, 164, 190, 255),
    "iron": (213, 227, 239, 255), "golden": (255, 206, 93, 255),
    "diamond": (70, 239, 219, 255), "netherite": (206, 108, 225, 255),
}


def png_bytes(pixels):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    height, width = len(pixels), len(pixels[0])
    raw = b"".join(b"\0" + bytes(c for px in row for c in px) for row in pixels)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color[:3]) + (color[3],)


def make_block(name, seed):
    rng = random.Random(seed)
    if name in ORE_GEMS:
        palette = BLOCK_PALETTES["ore"]
    else:
        group = ("grass" if name in ("grass_top", "grass_side") else
                 "wood" if "planks" in name or "log" in name else
                 "dirt" if name in ("dirt", "coarse_dirt", "rooted_dirt", "podzol_side") else
                 "sand" if name in ("sand", "red_sand") else
                 "gravel" if name == "gravel" else
                 "obsidian" if name in ("obsidian", "crying_obsidian") else
                 "netherrack" if name in ("netherrack", "crimson_nylium_side", "warped_nylium_side") else
                 "end_stone" if name == "end_stone" else "cobblestone" if "cobble" in name else "stone")
        palette = BLOCK_PALETTES[group]

    pixels = []
    for y in range(16):
        row = []
        for x in range(16):
            if name in ORE_GEMS:
                base = palette[rng.choices(range(2), weights=(2, 5))[0]]
                is_gem = ((x * 7 + y * 11 + seed) % 17 in (0, 1, 2))
                if is_gem:
                    gem = GEMS[ORE_GEMS[name]]
                    row.append(gem if (x + y + seed) % 3 else shade(gem, 0.62))
                else:
                    row.append(base)
                continue
            if name == "grass_top":
                i = 1 + (x * 5 + y * 7 + (x * y) % 11) % 3
                if (x * 3 + y * 5) % 29 == 0:
                    i = 3
            elif name == "grass_side" and y < 3:
                i = 1 + (x + y * 3) % 3
            elif name == "grass_side" and y < 5:
                i = 0 if (x + y) % 4 else 1
            elif "planks" in name:
                i = 0 if x % 6 == 0 else (3 if y % 8 == 3 and x % 7 == 2 else 1 + (x + y // 4) % 2)
            elif name in ("sand", "red_sand"):
                i = max(0, min(3, 1 + int(1.3 * math.sin(x * 0.55 + y * 0.2))))
            elif "obsidian" in name and (x + y * 2) % 17 == 0:
                i = 3
            else:
                i = rng.choices(range(4), weights=(3, 5, 3, 1))[0]
                if "cobble" in name and (x + y * 3) % 7 == 0:
                    i = 0
            row.append(palette[i])
        pixels.append(row)
    return png_bytes(pixels)


def line(pixels, points, color):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for n in range(steps + 1):
            x, y = round(x0 + (x1 - x0) * n / steps), round(y0 + (y1 - y0) * n / steps)
            if 0 <= x < 16 and 0 <= y < 16:
                pixels[y][x] = color
                if x + 1 < 16:
                    pixels[y][x + 1] = shade(color, 0.60)


def make_tool(kind, material):
    pixels = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    metal = MATERIALS[material]
    bright = shade(metal, 1.16)
    dark = shade(metal, 0.62)
    handle = (73, 51, 113, 255)
    if kind == "sword":
        line(pixels, [(3, 13), (11, 5), (13, 2)], bright)
        for x, y in ((12, 3), (10, 5), (9, 6)):
            pixels[y][x] = metal
        line(pixels, [(5, 9), (8, 12)], (64, 225, 226, 255))
        line(pixels, [(4, 12), (7, 15)], handle)
        line(pixels, [(2, 12), (5, 15)], dark)
    elif kind == "pickaxe":
        line(pixels, [(3, 3), (12, 3), (13, 4), (11, 6), (7, 6)], metal)
        line(pixels, [(7, 5), (8, 8), (9, 11), (11, 14)], handle)
        line(pixels, [(3, 4), (5, 5)], bright)
    elif kind == "axe":
        line(pixels, [(4, 3), (9, 3), (9, 7), (7, 8)], bright)
        line(pixels, [(9, 5), (12, 6), (10, 9)], metal)
        line(pixels, [(7, 7), (8, 10), (9, 13), (11, 15)], handle)
    else:
        line(pixels, [(4, 3), (12, 3), (10, 6), (7, 6)], bright)
        line(pixels, [(7, 6), (8, 9), (10, 12), (12, 15)], handle)
        line(pixels, [(3, 4), (6, 4)], metal)
    return png_bytes(pixels)


def make_hit_spark():
    pixels = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            distance = abs(dx) + abs(dy)
            if distance < 2.4:
                pixels[y][x] = (242, 255, 255, 255)
            elif distance < 4 and (int(dx) == 0 or int(dy) == 0 or (x + y) % 3 == 0):
                pixels[y][x] = (62, 247, 232, 245)
            elif distance < 6 and (x * 7 + y * 11) % 9 == 0:
                pixels[y][x] = (183, 92, 255, 230)
    return png_bytes(pixels)


def particle_effect():
    return {
        "format_version": "1.10.0",
        "particle_effect": {
            "description": {
                "identifier": "prizrak:hit_spark",
                "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/particle/prizrak_spark"}
            },
            "components": {
                "minecraft:emitter_rate_instant": {"num_particles": 10},
                "minecraft:emitter_lifetime_once": {"active_time": 0.05},
                "minecraft:emitter_shape_sphere": {"radius": 0.18, "surface_only": True},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.42},
                "minecraft:particle_initial_speed": 1.0,
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -2.0, 0], "linear_drag_coefficient": 0.25},
                "minecraft:particle_appearance_billboard": {
                    "size": [0.09, 0.09], "facing_camera_mode": "lookat_xyz",
                    "uv": {"texture_width": 16, "texture_height": 16, "uv": [0, 0], "uv_size": [16, 16]}
                },
                "minecraft:particle_appearance_tinting": {"color": [0.60, 0.45, 1.0, 1.0]}
            }
        }
    }


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    destination.mkdir(parents=True, exist_ok=True)
    resource = destination / "Prizrak_Neon_Resources"
    behavior = destination / "Prizrak_Neon_Behavior"

    block_keys = [
        "stone", "cobblestone", "dirt", "grass_top", "grass_side", "planks_oak", "sand", "red_sand", "gravel",
        "obsidian", "crying_obsidian", "coal_ore", "iron_ore", "gold_ore", "diamond_ore", "redstone_ore", "lapis_ore",
        "emerald_ore", "deepslate_coal_ore", "deepslate_iron_ore", "deepslate_gold_ore", "deepslate_diamond_ore",
        "deepslate_redstone_ore", "deepslate_lapis_ore", "deepslate_emerald_ore", "netherrack", "end_stone"
    ]
    texture_dir = resource / "textures" / "blocks"
    texture_dir.mkdir(parents=True, exist_ok=True)
    write_json(resource / "manifest.json", {
        "format_version": 2,
        "header": {"name": "Prizrak: Neon Cosmos Resources", "description": "Оригинальные космические неоновые текстуры и эффекты попадания.", "uuid": RP_UUID, "version": [1, 0, 0], "min_engine_version": [1, 20, 0]},
        "modules": [{"type": "resources", "uuid": RP_MODULE_UUID, "version": [1, 0, 0]}],
        "metadata": {"authors": ["Prizrak"], "license": "All Rights Reserved"}
    })
    for key in block_keys:
        (texture_dir / f"{key}.png").write_bytes(make_block(key, sum(map(ord, key))))

    item_dir = resource / "textures" / "items"
    item_dir.mkdir(parents=True, exist_ok=True)
    item_entries = {}
    tool_kinds = ("sword", "pickaxe", "axe", "shovel")
    for material in MATERIALS:
        item_kind = "golden" if material == "golden" else material
        for kind in tool_kinds:
            name = f"{item_kind}_{kind}"
            (item_dir / f"{name}.png").write_bytes(make_tool(kind, material))
            item_entries[name] = {"textures": f"textures/items/{name}"}
    for name in ("bow_standby", "arrow", "shield", "trident"):
        # Preserve vanilla artwork for items not yet custom-designed.
        pass
    write_json(resource / "textures" / "terrain_texture.json", {
        "resource_pack_name": "Prizrak: Neon Cosmos", "texture_name": "atlas.terrain",
        "texture_data": {key: {"textures": f"textures/blocks/{key}"} for key in block_keys}
    })
    write_json(resource / "textures" / "item_texture.json", {
        "resource_pack_name": "Prizrak: Neon Cosmos", "texture_name": "atlas.items", "texture_data": item_entries
    })
    particle_dir = resource / "particles"
    write_json(particle_dir / "prizrak_hit.particle.json", particle_effect())
    particle_texture = resource / "textures" / "particle" / "prizrak_spark.png"
    particle_texture.parent.mkdir(parents=True, exist_ok=True)
    particle_texture.write_bytes(make_hit_spark())

    write_json(behavior / "manifest.json", {
        "format_version": 2,
        "header": {"name": "Prizrak: Neon Cosmos Effects", "description": "Single-player cosmetic hit-spark effect.", "uuid": BP_UUID, "version": [1, 0, 0], "min_engine_version": [1, 20, 0]},
        "modules": [
            {"type": "data", "uuid": BP_MODULE_UUID, "version": [1, 0, 0]},
            {"type": "script", "language": "javascript", "uuid": BP_SCRIPT_UUID, "version": [1, 0, 0], "entry": "scripts/main.js"}
        ],
        "dependencies": [
            {"uuid": RP_UUID, "version": [1, 0, 0]},
            {"module_name": "@minecraft/server", "version": "1.9.0"}
        ]
    })
    script = '''import { world } from "@minecraft/server";\n\nworld.afterEvents.entityHitEntity.subscribe((event) => {\n  const target = event.hitEntity;\n  const location = target.location;\n  target.dimension.spawnParticle("prizrak:hit_spark", {\n    x: location.x,\n    y: location.y + 1,\n    z: location.z,\n  });\n});\n'''
    script_path = behavior / "scripts" / "main.js"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(script, encoding="utf-8")

    output = destination / "prizrak-neon-cosmos-v1.mcaddon"
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for pack in (resource, behavior):
            for path in pack.rglob("*"):
                if path.is_file():
                    archive.write(path, path.relative_to(destination))

    with ZipFile(output) as archive:
        names = set(archive.namelist())
        required = {
            "Prizrak_Neon_Resources/manifest.json", "Prizrak_Neon_Resources/textures/terrain_texture.json",
            "Prizrak_Neon_Resources/textures/item_texture.json", "Prizrak_Neon_Resources/particles/prizrak_hit.particle.json",
            "Prizrak_Neon_Behavior/manifest.json", "Prizrak_Neon_Behavior/scripts/main.js"
        }
        assert required <= names
        assert json.loads(archive.read("Prizrak_Neon_Resources/manifest.json"))["header"]["uuid"] == RP_UUID
        assert json.loads(archive.read("Prizrak_Neon_Behavior/manifest.json"))["header"]["uuid"] == BP_UUID
        assert len([n for n in names if n.startswith("Prizrak_Neon_Resources/textures/blocks/") and n.endswith(".png")]) == len(block_keys)
        assert len(item_entries) == len(MATERIALS) * len(tool_kinds)
    print(f"Created and validated {output}")


if __name__ == "__main__":
    main()
