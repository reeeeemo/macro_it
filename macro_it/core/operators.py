# pyright: reportInvalidTypeForm=false

import bpy  # type: ignore


class MACROIT_OT_add_operator(bpy.types.Operator):
    bl_idname = "macroit.add_operator"
    bl_label = "Add Operator"
    bl_description = "Add an operator to the current macro"

    index: bpy.props.IntProperty()

    def execute(self, ctx):
        wm = ctx.window_manager

        source = wm.macro_operators[self.index]
        item = wm.macro_curops.add()
        item.name = source.name
        item.operator_id = source.operator_id

        return {"FINISHED"}

class MACROIT_OT_remove_operator(bpy.types.Operator):
    bl_idname = "macroit.remove_operator"
    bl_label = "Remove Operator"
    bl_description = "Remove an operator from the current macro"

    index: bpy.props.IntProperty()

    def execute(self, ctx):
        wm = ctx.window_manager

        if not 0 <= self.index < len(wm.macro_curops):
            return {"CANCELLED"}

        wm.macro_curops.remove(self.index)
        wm.macro_curops_index = max(0, min(wm.macro_curops_index, len(wm.macro_curops) - 1))

        return {"FINISHED"}

class MACROIT_OT_add_macro(bpy.types.Operator):
    bl_idname = "macroit.add_macro"
    bl_label = "Add Macro"
    bl_description = "Add a macro"

    index: bpy.props.IntProperty()

    def execute(self, ctx):
        wm = ctx.window_manager

        item = wm.macro_macros.add()
        item.name = "TODO"
        item.operator_id = "TODO"

        return {"FINISHED"}

class MACROIT_OT_remove_macro(bpy.types.Operator):
    bl_idname = "macroit.remove_macro"
    bl_label = "Remove Operator"
    bl_description = "Remove a macro"

    index: bpy.props.IntProperty()

    def execute(self, ctx):
        wm = ctx.window_manager

        if not 0 <= self.index < len(wm.macro_macros):
            return {"CANCELLED"}

        wm.macro_macros.remove(self.index)

        return {"FINISHED"}

class MACROIT_OT_move_operator(bpy.types.Operator):
    bl_idname = "macroit.move_operator"
    bl_label = "Move Operator"
    bl_description = "Move an operator in a direction of the hierarchy"

    direction: bpy.props.IntProperty()

    def execute(self, ctx):
        wm = ctx.window_manager
        index = wm.macro_curops_index
        target = index + self.direction

        if not 0 <= index < len(wm.macro_curops) or not 0 <= target < len(wm.macro_curops):
            return {"CANCELLED"}

        wm.macro_curops.move(index, target)
        wm.macro_curops_index = target

        return {"FINISHED"}

class MACROIT_OT_set_keybind(bpy.types.Operator):
    bl_idname = "macroit.set_keybind"
    bl_label = "Set Keybind"
    bl_description = "Set a keybind"

    def execute(self, ctx):
        pass
