#!/usr/bin/env python3
"""Build an original, non-horror twilight resource pack for Bedrock."""

import json
import math
import random
import struct
import sys
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

PACK_UUID = "bb735461-01e3-48bd-92ba-4ec1cb4a8f51"
MODULE_UUID = "29d7133e-eaa7-4af6-9cbd-890ef918469e"
PALETTES = {
    "stone": [(44, 49, 73, 255), (57, 64, 92, 255), (76, 80, 111, 255), (119, 111, 165, 255)],
    "cobblestone": [(39, 43, 65, 255), (52, 58, 83, 255), (69, 72, 101, 255), (100, 92, 143, 255)],
    "dirt": [(70, 56, 83, 255), (86, 67, 99, 255), (103, 78, 111, 255), (144, 116, 153, 255)],
    "grass": [(93, 134, 128, 255), (111, 151, 139, 255), (133, 167, 146, 255), (174, 192, 165, 255)],
    "wood": [(86, 65, 101, 255), (104, 79, 119, 255), (125, 99, 140, 255), (169, 139, 173, 255)],
    "sand": [(190, 166, 157, 255), (207, 183, 166, 255), (224, 199, 176, 255), (239, 218, 198, 255)],
    "gravel": [(103, 103, 123, 255), (123, 122, 140, 255), (146, 142, 155, 255), (178, 169, 175, 255)],
    "obsidian": [(26, 29, 48, 255), (39, 41, 66, 255), (56, 53, 87, 255), (112, 99, 157, 255)],
    "glass": [(139, 164, 190, 95), (184, 203, 218, 135), (231, 231, 228, 185), (255, 255, 255, 220)],
}


def png_bytes(pixels):
    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    height, width = len(pixels), len(pixels[0])
    rows = b"".join(b"\0" + bytes(channel for pixel in row for channel in pixel) for row in pixels)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def texture(kind, seed):
    rng = random.Random(seed)
    palette_key = {
        "stone": "stone", "cobblestone": "cobblestone", "dirt": "dirt",
        "grass_top": "grass", "grass_side": "grass", "planks_oak": "wood",
        "sand": "sand", "gravel": "gravel", "obsidian": "obsidian", "glass": "glass",
    }[kind]
    palette = PALETTES[palette_key]
    pixels = []
    for y in range(16):
        row = []
        for x in range(16):
            if kind == "grass_top":
                index = 1 + ((x * 7 + y * 11 + (x * y) % 5) % 3)
                if (x + 2 * y) % 13 == 0:
                    index = 3
            elif kind == "grass_side" and y < 4:
                index = 1 + ((x + y * 3) % 3)
            elif kind == "grass_side" and y < 6:
                index = 0 if (x + y) % 5 else 1
            elif kind == "planks_oak":
                grain = (x + (y // 5) * 2) % 7
                index = 0 if grain == 0 else (3 if grain == 4 and y % 5 == 2 else 1 + (x + y // 3) % 2)
            elif kind == "sand":
                dune = int(1.5 * math.sin(x * 0.7 + y * 0.3))
                index = max(0, min(3, 1 + dune + (1 if (x * 3 + y * 5) % 19 == 0 else 0)))
            elif kind == "glass":
                edge = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                index = 3 if edge and (x + y) % 3 else (2 if edge else 0)
            else:
                index = rng.choices(range(4), weights=(3, 5, 3, 1))[0]
                if kind == "cobblestone":
                    seam = (x + (y // 5) * 3) % 8 == 0 or y in (0, 7, 15)
                    index = 0 if seam else max(1, index)
                elif kind == "obsidian" and (x + 2 * y) % 17 == 0:
                    index = 3
                elif kind == "dirt" and (x * 5 + y * 3) % 23 == 0:
                    index = 3
            row.append(palette[index])
        pixels.append(row)
    return png_bytes(pixels)


def ghost_icon():
    size = 128
    transparent = (0, 0, 0, 0)
    pixels = [[transparent for _ in range(size)] for _ in range(size)]
    for y in range(14, 115):
        for x in range(14, 115):
            dx, dy = x - 64, y - 59
            inside = (dx * dx) / (37 * 37) + (dy * dy) / (43 * 43) <= 1
            if inside:
                pixels[y][x] = (174, 183, 220, 255) if (x + y) % 9 else (213, 209, 239, 255)
    for x, y in ((51, 56), (77, 56)):
        for oy in range(4):
            for ox in range(4):
                pixels[y + oy][x + ox] = (53, 61, 91, 255)
    for x in range(29, 100):
        pixels[100 + (x % 5) // 2][x] = (174, 183, 220, 255)
    for i in range(15):
        x = 20 + i * 7
        y = 16 + (i * 13) % 17
        pixels[y][x] = (234, 224, 196, 255)
    return png_bytes(pixels)


def main():
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    destination.mkdir(parents=True, exist_ok=True)
    pack_root = destination / "prizrak_ghost_style"
    texture_dir = pack_root / "textures" / "blocks"
    texture_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "format_version": 2,
        "header": {
            "name": "Prizrak: Twilight",
            "description": "Мягкие сумеречные цвета и оригинальные текстуры блоков.",
            "uuid": PACK_UUID,
            "version": [1, 1, 0],
            "min_engine_version": [1, 20, 0]
        },
        "modules": [{"type": "resources", "uuid": MODULE_UUID, "version": [1, 1, 0]}],
        "metadata": {"authors": ["Prizrak"], "license": "All Rights Reserved"}
    }
    (pack_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (pack_root / "pack_icon.png").write_bytes(ghost_icon())

    texture_names = ["stone", "cobblestone", "dirt", "grass_top", "grass_side", "planks_oak", "sand", "gravel", "obsidian", "glass"]
    for name in texture_names:
        (texture_dir / f"{name}.png").write_bytes(texture(name, sum(map(ord, name))))

    atlas = {name: {"textures": f"textures/blocks/{name}"} for name in texture_names}
    (pack_root / "textures" / "terrain_texture.json").write_text(json.dumps({
        "resource_pack_name": "Prizrak: Twilight",
        "texture_name": "atlas.terrain",
        "texture_data": atlas
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    output = destination / "prizrak-twilight-v1.1.mcpack"
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in pack_root.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(pack_root))

    with ZipFile(output) as archive:
        names = set(archive.namelist())
        assert "manifest.json" in names and "pack_icon.png" in names
        loaded_manifest = json.loads(archive.read("manifest.json"))
        assert loaded_manifest["header"]["uuid"] == PACK_UUID
        for name in texture_names:
            content = archive.read(f"textures/blocks/{name}.png")
            assert content.startswith(b"\x89PNG\r\n\x1a\n"), name
        assert json.loads(archive.read("textures/terrain_texture.json"))["texture_data"].keys() == set(texture_names)
    print(f"Created and validated {output}")


if __name__ == "__main__":
    main()
