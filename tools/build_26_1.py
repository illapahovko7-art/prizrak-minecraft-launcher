#!/usr/bin/env python3
"""Build and retarget the original add-on for Minecraft Bedrock 26.1."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
BUILD = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
BUILD.mkdir(parents=True, exist_ok=True)
OUTPUT = BUILD / "prizrak-neon-cosmos-v26.1.mcaddon"

with tempfile.TemporaryDirectory() as temporary_directory:
    temporary_build = Path(temporary_directory)
    subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_resource_pack.py"), str(temporary_build)],
        check=True,
    )
    source = temporary_build / "prizrak-neon-cosmos-v1.mcaddon"
    with ZipFile(source) as source_archive, ZipFile(OUTPUT, "w", ZIP_DEFLATED) as output_archive:
        for entry in source_archive.infolist():
            data = source_archive.read(entry.filename)
            if entry.filename.endswith("/manifest.json"):
                manifest = json.loads(data)
                manifest["header"]["min_engine_version"] = [26, 1, 0]
                manifest["header"]["version"] = [2, 0, 0]
                for module in manifest.get("modules", []):
                    module["version"] = [2, 0, 0]
                for dependency in manifest.get("dependencies", []):
                    if dependency.get("uuid") == "bb735461-01e3-48bd-92ba-4ec1cb4a8f51":
                        dependency["version"] = [2, 0, 0]
                data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            output_archive.writestr(entry, data)

with ZipFile(OUTPUT) as archive:
    manifests = [json.loads(archive.read(name)) for name in archive.namelist() if name.endswith("/manifest.json")]
    assert len(manifests) == 2
    assert all(manifest["header"]["min_engine_version"] == [26, 1, 0] for manifest in manifests)
    assert all(manifest["header"]["version"] == [2, 0, 0] for manifest in manifests)
    behavior = next(manifest for manifest in manifests if any(module["type"] == "script" for module in manifest["modules"]))
    assert any(dependency.get("module_name") == "@minecraft/server" for dependency in behavior["dependencies"])
print(f"Created and validated {OUTPUT}")
