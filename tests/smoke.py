# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from the project root with Blender's bundled Python.

blender --background --factory-startup --python-exit-code 1 --python tests/smoke.py
"""

import runpy
from math import isclose
from pathlib import Path

import bpy


GROUPS = {
    "frame", "wheels", "suspension", "brakes", "powertrain",
    "cooling", "electrical", "exhaust", "fuel", "steering",
}


def snapshot(scene):
    layer = scene.view_layers[0]
    return layer.objects.active, {
        obj: (obj.name, obj.data, obj.select_get(view_layer=layer), obj.matrix_world.copy())
        for obj in scene.objects
    }


def check_parts(scene, highlight):
    scene.view_layers[0].update()
    parts = [obj for obj in scene.objects if obj["ad_group"] != "studio"]
    assert {obj["ad_group"] for obj in parts} == GROUPS
    ids = {obj["ad_id"] for obj in parts}
    assert len(ids) == len(parts), "Duplicate part IDs"

    # Blender appends .001, .002, etc. when multiple builds share the file.
    coils = [obj for obj in parts if obj.name.startswith("Ignition coil ")]
    assert sorted(obj.name.split(".")[0] for obj in coils) == [
        f"Ignition coil {n}" for n in range(1, 5)
    ]
    expected = set()
    if highlight == "coil-3":
        expected = {obj for obj in coils if obj.name.split(".")[0] == "Ignition coil 3"}
    elif highlight == "brakes":
        expected = {obj for obj in parts if obj["ad_group"] == "brakes"}
    assert {obj for obj in scene.objects if obj.get("ad_highlight")} == expected

    # Check each wheel independently, even if a tyre has separate tread meshes.
    bottoms = {}
    for obj in parts:
        if obj["ad_group"] != "wheels" or obj.type != "MESH":
            continue
        matrix = obj.matrix_world
        corner = (matrix.translation.x > 0, matrix.translation.y > 0)
        low = min((matrix @ v.co).z for v in obj.data.vertices)
        bottoms[corner] = min(bottoms.get(corner, low), low)
    assert len(bottoms) == 4, "Expected wheels in all four corners"
    for corner, bottom in bottoms.items():
        assert isclose(bottom, 0.08, abs_tol=0.001), (corner, bottom)
    return ids


def main():
    original = bpy.context.scene
    state = snapshot(original)
    initial = set(bpy.data.scenes)
    script = Path(__file__).resolve().parents[1] / "chassis.py"
    build = runpy.run_path(str(script))["build_chassis"]
    try:
        build(highlight="unknown-part")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid highlight accepted")
    assert set(bpy.data.scenes) == initial

    reference = None
    for mode in ("none", "coil-3", "brakes"):
        before = set(bpy.data.scenes)
        scene = build() if mode == "none" else build(highlight=mode)
        assert isinstance(scene, bpy.types.Scene) and scene not in before
        assert set(bpy.data.scenes) == before | {scene}
        assert snapshot(original) == state, "Original scene or selection changed"
        ids = check_parts(scene, mode)
        if reference is None:
            reference = ids
        assert ids == reference, "Unstable part IDs"
    print(f"PASS: {len(reference)} parts, three builds and an invalid highlight")


if __name__ == "__main__":
    main()
