# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the sidebar operators in a factory-startup Blender process."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import bpy


root = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("autodoctor_chassis", root / "__init__.py")
addon = module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)

addon.register()
try:
    context = bpy.context
    original = context.scene
    assert not bpy.ops.autodoctor.apply_highlight.poll()
    context.window_manager.autodoctor_highlight = 'coil-3'
    assert bpy.ops.autodoctor.generate() == {'FINISHED'}
    scene = context.scene
    assert scene != original
    coil = next(o for o in scene.objects if o.get("ad_target") == "coil-3")
    accent = scene["ad_accent"]
    assert coil.active_material == accent
    first_mesh = coil.data
    for target in addon.HIGHLIGHTS:
        context.window_manager.autodoctor_highlight = target
        assert bpy.ops.autodoctor.apply_highlight() == {'FINISHED'}
        for obj in scene.objects:
            if "ad_id" not in obj:
                continue
            active = target in (obj["ad_group"], obj.get("ad_target"))
            assert (obj.active_material == accent) == active, (target, obj.name)
            assert bool(obj["ad_highlight"]) == active
    assert first_mesh == coil.data
    assert len(bpy.data.scenes) == 2
    print(f"PASS: sidebar operators and {len(addon.HIGHLIGHTS)} material states")
finally:
    addon.unregister()
