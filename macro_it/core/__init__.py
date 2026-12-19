import bpy  # type: ignore
from bpy.app.handlers import persistent  # type: ignore
from .properties import MACROIT_PG_operator, MACROIT_PG_macro, MACROIT_PG_binding
from .operators import (
    MACROIT_OT_add_macro, MACROIT_OT_add_operator, MACROIT_OT_move_operator, 
    MACROIT_OT_remove_macro, MACROIT_OT_remove_operator, MACROIT_OT_set_keybind
)
from .registers import register_macro, unregister_macro, registered_macros
from .storage import load_macros_json

properties = (
    MACROIT_PG_operator,
    MACROIT_PG_binding,
    MACROIT_PG_macro,
)

operators = (
    MACROIT_OT_add_macro,
    MACROIT_OT_add_operator,
    MACROIT_OT_remove_macro,
    MACROIT_OT_remove_operator,
    MACROIT_OT_move_operator,
    MACROIT_OT_set_keybind,
)

collection_properties = [
    ("macro_operators", MACROIT_PG_operator), 
    ("macro_curops", MACROIT_PG_operator), 
    ("macro_macros", MACROIT_PG_macro)
]

excluded_categories = {
    "macroit"
}

def macro_CP_factory(attr_name, type=MACROIT_PG_operator):
    setattr(
        bpy.types.WindowManager, 
        attr_name,
        (bpy.props.CollectionProperty(type=type))
    )
    setattr(
        bpy.types.WindowManager,
        f"{attr_name}_index",
        (bpy.props.IntProperty(default=0))
    )
    return attr_name

def register():
    for cls in properties + operators:
        bpy.utils.register_class(cls)

    ### init operators, cur ops to bind, & cur macros ###
    for attr, typ in collection_properties:
        macro_CP_factory(attr, typ)

    bpy.types.WindowManager.temp_macro = bpy.props.PointerProperty(
        type=MACROIT_PG_macro
    )

    bpy.app.handlers.load_post.append(refresh_operators)
    refresh_operators()

    bpy.app.handlers.load_post.append(load_macros)
    load_macros()

@persistent
def load_macros(_filepath=None):
    wm = bpy.context.window_manager
    wm.macro_macros.clear()

    all_macros = load_macros_json()
    for m in all_macros:
        item = wm.macro_macros.add()
        item.from_dict(m)
        if item.identifier not in registered_macros:
            register_macro(wm, item)

@persistent
def refresh_operators(_filepath=None):
    wm = bpy.context.window_manager
    wm.macro_operators.clear()

    for category in dir(bpy.ops):
        if category in excluded_categories:
            continue
        module = getattr(bpy.ops, category)

        for name in dir(module):
            operator = getattr(module, name)
            op_obj = wm.macro_operators.add()
            op_obj.name = f"{category.title()}: {operator.get_rna_type().name}"
            op_obj.operator_id = operator.idname_py()

def unregister():
    bpy.app.handlers.load_post.remove(refresh_operators)
    bpy.app.handlers.load_post.remove(load_macros)

    wm = bpy.context.window_manager
    for _id in list(registered_macros):
        unregister_macro(_id)

    for attr, _ in collection_properties:
        delattr(bpy.types.WindowManager, attr)
        delattr(bpy.types.WindowManager, f"{attr}_index")

    del bpy.types.WindowManager.temp_macro

    for cls in reversed(properties + operators):
        bpy.utils.unregister_class(cls)
