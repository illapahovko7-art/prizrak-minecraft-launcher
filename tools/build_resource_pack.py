#!/usr/bin/env python3
"""Build a small, original ghost-themed Minecraft Bedrock resource pack."""

import json
import random
import struct
import sys
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

PACK_UUID = "bb735461-01e3-48bd-92ba-4ec1cb4a8f51"
MODULE_UUID = "29d7133e-eaa7-4af6-9cbd-890ef918469e"


def png_bytes(pixels):
    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    height = len(pixels)
    width = len(pixels[0])
    rows = b"".join(b"\0" + bytes(channel for pixel in row for channel in pixel) for row in pixels)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


def texture(kind, seed):
    rng = random.Random(seed)
    palette = {
        "stone": [(25, 27, 45, 255), (40, 40, 66, 255), (75, 67, 112, 255), (135, 120, 209, 255)],
        "cobblestone": [(23, 25, 42, 255), (37, 38, 63, 255), (70, 63, 103, 255), (117, 102, 182, 255)],
        "dirt": [(31, 24, 49, 255), (47, 34, 69, 255), (78, 53, 102, 255), (120, 89, 153, 255)],
        "grass_side": [(41, 28, 73, 255), (78, 59, 130, 255), (36, 34, 58, 255), (61, 58, 87, 255)],
        "planks_oak": [(35, 29, 59, 255), (51, 42, 83, 255), (81, 67, 125, 255), (130, 111, 190, 255)],
    }[kind]
    pixels = []
    for y in range(16):
        row = []
        for x in range(16):
            if kind == "grass_side" and y < 4:
                color = palette[rng.choices(range(2), weights=(3, 1))[0]]
            elif kind == "planks_oak" and y in (0, 7, 15):
                color = palette[0]
            elif kind == "cobblestone" and (x in (0, 7, 15) or y in (0, 7, 15)):
                color = palette[0]
            else:
                color = palette[rng.choices(range(4), weights=(5, 6, 3, 1))[0]]
            if (x + y * 3 + seed) % 29 == 0:
                color = palette[3]
            row.append(color)
        pixels.append(row)
    return png_bytes(pixels)


def main():
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    destination.mkdir(parents=True, exist_ok=True)
    pack_root = destination / "prizrak_ghost_style"
    texture_dir = pack_root / "textures" / "blocks"
    texture_dir.mkdir(parents=True, exist_ok=True)

    (pack_root / "manifest.json").write_text(json.dumps({
        "format_version": 2,
        "header": {
            "name": "Prizrak: Ghost Style",
            "description": "Бесплатные оригинальные сумеречные текстуры для мира Minecraft.",
            "uuid": PACK_UUID,
            "version": [1, 0, 0],
            "min_engine_version": [1, 20, 0]
        },
        "modules": [{"type": "resources", "uuid": MODULE_UUID, "version": [1, 0, 0]}],
        "metadata": {"authors": ["Prizrak"], "license": "All Rights Reserved"}
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    texture_names = {
        "stone": "stone",
        "cobblestone": "cobblestone",
        "dirt": "dirt",
        "grass_side": "grass_side",
        "planks_oak": "planks_oak",
    }
    for name in texture_names:
        (texture_dir / f"{name}.png").write_bytes(png_bytes(texture(name, sum(map(ord, name)))))

    atlas = {name: {"textures": f"textures/blocks/{path}"} for name, path in texture_names.items()}
    (pack_root / "textures" / "terrain_texture.json").write_text(json.dumps({
        "resource_pack_name": "Prizrak: Ghost Style",
        "texture_name": "atlas.terrain",
        "texture_data": atlas
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    output = destination / "prizrak-ghost-style.mcpack"
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in pack_root.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(pack_root))
    print(f"Created {output}")


if __name__ == "__main__":
    main()
