# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the GLB and part index from a fresh command-line build, without Blender."""

import json
from pathlib import Path
import struct
import sys


def check_export(folder):
    assert (folder / "chassis.blend").stat().st_size > 0
    parts = json.loads((folder / "parts.json").read_text(encoding="utf-8"))
    data = (folder / "chassis.glb").read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
    model = json.loads(data[20:20 + length])
    assert len(model["nodes"]) == len(parts)
    assert not model.get("cameras")
    assert all("uri" not in buf for buf in model["buffers"])
    seen = set()
    for node in model["nodes"]:
        extra = node["extras"]
        key = extra["ad_id"]
        assert key not in seen and extra["ad_group"] != "studio"
        seen.add(key)
        assert parts[key] == {
            "group": extra["ad_group"], "name": node["name"],
            "highlighted": bool(extra["ad_highlight"]),
        }, key
        for primitive in model["meshes"][node["mesh"]]["primitives"]:
            name = model["materials"][primitive["material"]]["name"]
            assert name.startswith("AD | Highlight") == parts[key]["highlighted"], key
    assert seen == parts.keys()
    print(f"PASS: {len(seen)} GLB nodes match parts.json")


if __name__ == "__main__":
    check_export(Path(sys.argv[1]))
