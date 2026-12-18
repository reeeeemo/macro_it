from contextlib import suppress
import bpy # type: ignore

class MACROIT_UL(bpy.types.UIList):
    """Superclass for any UL element inside this extension."""
    def draw_item(self, ctx, layout, data, item, icon, active_data, active_propname, idx):
        raise NotImplementedError("Subclass must define a draw_item.")

    def draw_filter(self, ctx, layout):
        layout.prop(self, "filter_name", text="", icon="VIEWZOOM")

    def filter_items(self, ctx, data, propname):
        items = getattr(data, propname)

        flags = bpy.types.UI_UL_list.filter_items_by_name(
            self.filter_name, self.bitflag_filter_item, items
        )
        return flags, []

class MACROIT_UL_operators(MACROIT_UL):
    """UList of Blender operators."""
    def draw_item(self, ctx, layout, data, item, icon, active_data, active_propname, idx):
        row = layout.row(align=True)
        row.label(text=item.name, icon="TOOL_SETTINGS")

        op = row.operator(
            "macroit.add_operator",
            text="",
            icon="ADD",
            emboss=False
        )
        op.index = idx


class MACROIT_UL_macros(MACROIT_UL):
    """UList of current macros. TODO: Will change at some point to include key as well."""
    def draw_item(self, ctx, layout, data, item, icon, active_data, active_propname, idx):
        row = layout.row(align=True)
        row.label(text=item.name, icon="TOOL_SETTINGS")

        op = row.operator(
            "macroit.remove_macro",
            text="",
            icon="X",
            emboss=False
        )
        op.index = idx


class MACROIT_UL_cur_ops(MACROIT_UL):
    """UList of current operators to bind to a macro."""
    def draw_item(self, ctx, layout, data, item, icon, active_data, active_propname, idx):
        row = layout.row(align=True)
        row.label(text=item.name, icon="TOOL_SETTINGS")

        op = row.operator(
            "macroit.remove_operator",
            text="",
            icon="X",
            emboss=False
        )
        op.index = idx

class MACROIT_PT_main(bpy.types.Panel):
    bl_label = "Macro Bindings"
    bl_idname = "MACROIT_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MacroIt"

    def draw(self, ctx):
        layout = self.layout
        wm = ctx.window_manager

        layout.label(text="Available Operators", icon="KEYINGSET")

        layout.template_list(
            "MACROIT_UL_operators", "", wm, "macro_operators", wm, "macro_operators_index", rows=6
        )

        layout.label(text="Current Operators to bind", icon="KEYINGSET")
        row = layout.row()

        row.template_list(
            "MACROIT_UL_cur_ops", "",
            wm, "macro_curops",
            wm, "macro_curops_index",
            rows=6
        )
        col = row.column(align=True)
        col.operator("macroit.move_operator", text="", icon="TRIA_UP").direction = -1
        col.operator("macroit.move_operator", text="", icon="TRIA_DOWN").direction = 1

        # button to get keybinding and then bind

        row = layout.row()
        row.prop(wm, "macro_name", text="Name")
        row.operator("macroit.set_keybind", text="----")
        row.operator("macroit.add_macro", text="", icon="ADD")
        kc = wm.keyconfigs.addon
        km = kc.keymaps.new(
            name="Mesh",
            space_type="EMPTY"
        )
        kmi = km.keymap_items.new(
            "mesh.loopcut_slide",
            type="F",
            value="PRESS",
            ctrl=True
        )
        layout.prop(kmi, "type", text="", full_event=True)


        layout.label(text="Current Macros", icon="KEYINGSET")
        layout.template_list(
            "MACROIT_UL_macros", "", wm, "macro_macros", wm, "macro_macros_index", rows=6
        )
