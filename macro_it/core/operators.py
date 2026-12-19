# pyright: reportInvalidTypeForm=false

import bpy  # type: ignore
from uuid import uuid4
from .storage import save_macros_json

registered_macros = {}

def unregister_macro(id):
    macro, km, kmi = registered_macros.pop(id)

    km.keymap_items.remove(kmi)
    bpy.utils.unregister_class(macro)

def remove_macro(wm, index):
    if not 0 <= index < len(wm.macro_macros):
        return {"CANCELLED"}

    item = wm.macro_macros[index]

    unregister_macro(item.identifier)
    wm.macro_macros.remove(index)
    save_macros_json(wm)

    return {"FINISHED"}

def register_macro(wm, item):
    macro = type(
        f"MACROIT_OT_{item.identifier}",
        (bpy.types.Macro,),
        {
            "bl_idname": f"macroit.{item.identifier}",
            "bl_label": item.name
        }
    )
    bpy.utils.register_class(macro)

    for op in item.operators:
        cat, opname = op.operator_id.split(".")
        operator = getattr(getattr(bpy.ops, cat), opname)
        macro.define(operator.idname())

    km = wm.keyconfigs.addon.keymaps.new(name="3D View", space_type="VIEW_3D")
    kmi = km.keymap_items.new(
        macro.bl_idname,
        type=item.binding.key,
        value="PRESS",
        ctrl=item.binding.ctrl,
        shift=item.binding.shift,
        alt=item.binding.alt,
        oskey=item.binding.oskey
    )
    registered_macros[item.identifier] = (macro, km, kmi)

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

    def execute(self, ctx):
        wm = ctx.window_manager

        if not wm.temp_macro.name.strip():
            self.report({"WARNING"}, "Enter a macro name")
            return {"CANCELLED"}
        if not wm.macro_curops:
            self.report({"WARNING"}, "Add at least one operator")
            return {"CANCELLED"}
        if wm.temp_macro.binding.key == "NONE":
            self.report({"WARNING"}, "Select a key to bind macro")
            return {"CANCELLED"}
        for other_item in wm.macro_macros:
            if other_item.binding.display_name() == wm.temp_macro.binding.display_name():
                self.report({"WARNING"}, "Duplicate shortcut detected")
                return {"CANCELLED"}

        item = wm.macro_macros.add()

        ### add all operators currently stored ###
        for source in wm.macro_curops:
            op = item.operators.add()
            op.name = source.name
            op.operator_id = source.operator_id

        ### add all other information about item ###
        item.name = wm.temp_macro.name
        item.identifier = f"macro_{uuid4().hex}"
        source = wm.temp_macro.binding
        item.binding.key = source.key
        item.binding.ctrl = source.ctrl
        item.binding.shift = source.shift
        item.binding.alt = source.alt
        item.binding.oskey = source.oskey

        register_macro(wm, item)
        save_macros_json(wm)

        return {"FINISHED"}

class MACROIT_OT_remove_macro(bpy.types.Operator):
    bl_idname = "macroit.remove_macro"
    bl_label = "Remove Macro"
    bl_description = "Remove a macro"

    index: bpy.props.IntProperty()

    def execute(self, ctx):
        return remove_macro(ctx.window_manager, self.index)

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

    def invoke(self, ctx, event):
        ctx.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, ctx, event):
        wm = ctx.window_manager

        ### cancel if escape, else run until a non-supportive button is pressed ###
        if event.type == "ESC":
            return {"CANCELLED"}
        if event.value != "PRESS" or event.is_repeat:
            return {"RUNNING_MODAL"}
        if event.type in {
            "LEFT_CTRL", "RIGHT_CTRL",
            "LEFT_SHIFT", "RIGHT_SHIFT",
            "LEFT_ALT", "RIGHT_ALT",
            "OSKEY",
        }:
            return {"RUNNING_MODAL"}

        binding = wm.temp_macro.binding
        binding.alt = event.alt
        binding.ctrl = event.ctrl
        binding.shift = event.shift
        binding.oskey = event.oskey
        binding.key = event.type
        return {"FINISHED"}
