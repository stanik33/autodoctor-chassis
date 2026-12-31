# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender sidebar for AutoDoctor Chassis."""

import bpy
from mathutils import Vector

from .chassis import HIGHLIGHTS, build_chassis, set_highlight


def _frame_chassis(context, scene):
    """Set up only the viewport that launched the operator."""
    space = context.space_data
    if not isinstance(space, bpy.types.SpaceView3D):
        return

    view = space.region_3d
    view.view_perspective = 'ORTHO'
    view.view_location = (0.0, 0.0, 0.55)
    view.view_distance = 7.0
    if scene.camera:
        view.view_rotation = scene.camera.matrix_world.to_quaternion()
    else:
        view.view_rotation = Vector((-4, 5, -4)).to_track_quat('-Z', 'Y')
    space.shading.type = 'SOLID'
    space.shading.color_type = 'MATERIAL'


class AUTODOCTOR_OT_generate(bpy.types.Operator):
    bl_idname = "autodoctor.generate"
    bl_label = "Create New Scene"
    bl_description = "Build a chassis in a separate scene and switch to it"
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.window is not None and context.mode == 'OBJECT'

    def execute(self, context):
        try:
            scene = build_chassis(highlight=context.window_manager.autodoctor_highlight)
        except ValueError as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        context.window.scene = scene
        _frame_chassis(context, scene)
        return {'FINISHED'}


class AUTODOCTOR_OT_apply_highlight(bpy.types.Operator):
    bl_idname = "autodoctor.apply_highlight"
    bl_label = "Apply Highlight"
    bl_description = "Update the highlight in this chassis scene without rebuilding it"
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        scene = context.scene
        return bool(scene and scene.get("ad_version") and context.mode == 'OBJECT')

    def execute(self, context):
        try:
            set_highlight(context.scene, context.window_manager.autodoctor_highlight)
        except ValueError as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class AUTODOCTOR_PT_chassis(bpy.types.Panel):
    bl_label = "Chassis"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "AutoDoctor"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Highlight", icon='MATERIAL')
        layout.prop(context.window_manager, "autodoctor_highlight", text="")
        layout.separator()
        if context.scene.get("ad_version"):
            layout.operator("autodoctor.apply_highlight", icon='FILE_REFRESH')
        layout.operator("autodoctor.generate", icon='SCENE_DATA')
        if context.mode != 'OBJECT':
            layout.label(text="Switch to Object Mode", icon='INFO')


_CLASSES = (AUTODOCTOR_OT_generate, AUTODOCTOR_OT_apply_highlight, AUTODOCTOR_PT_chassis)


def register():
    bpy.types.WindowManager.autodoctor_highlight = bpy.props.EnumProperty(
        name="Highlight",
        description="Select a system or ignition coil to highlight",
        items=[(key, label, "") for key, label in HIGHLIGHTS.items()],
        default="none",
        options={'SKIP_SAVE'},
    )
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    del bpy.types.WindowManager.autodoctor_highlight
