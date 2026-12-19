import bpy  # type: ignore
from .storage import save_macros_json

registered_macros = {}

def unregister_macro(id):
    macro = registered_macros.pop(id, None)
    if macro is None:
        return
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is not None:
        km = kc.keymaps.get("3D View")
        if km is not None:
            kmi = km.keymap_items.get(macro.bl_idname)
            if kmi is not None:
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
    kc = wm.keyconfigs.addon
    if kc is None:  # unavailable keymaps
        return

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

    km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
    kmi = km.keymap_items.new(
        macro.bl_idname,
        type=item.binding.key,
        value="PRESS",
        ctrl=item.binding.ctrl,
        shift=item.binding.shift,
        alt=item.binding.alt,
        oskey=item.binding.oskey
    )
    registered_macros[item.identifier] = macro