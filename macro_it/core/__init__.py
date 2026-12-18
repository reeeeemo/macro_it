import bpy  # type: ignore
from bpy.app.handlers import persistent  # type: ignore
from .properties import MACROIT_PG_operator
from .operators import (
    MACROIT_OT_add_macro, MACROIT_OT_add_operator, MACROIT_OT_move_operator, 
    MACROIT_OT_remove_macro, MACROIT_OT_remove_operator
)

properties = (
    MACROIT_PG_operator,
)

operators = (
    MACROIT_OT_add_macro,
    MACROIT_OT_add_operator,
    MACROIT_OT_remove_macro,
    MACROIT_OT_remove_operator,
    MACROIT_OT_move_operator,
)

collection_properties = ["macro_operators", "macro_curops", "macro_macros"]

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
    for attr in collection_properties:
        macro_CP_factory(attr)

    bpy.types.WindowManager.macro_name = bpy.props.StringProperty(
        name="Macro Name",
        default=""
    )

    bpy.app.handlers.load_post.append(refresh_operators)
    refresh_operators()

@persistent
def refresh_operators(_filepath=None):
    wm = bpy.context.window_manager
    wm.macro_operators.clear()

    for category in dir(bpy.ops):
        module = getattr(bpy.ops, category)

        for name in dir(module):
            operator = getattr(module, name)
            op_obj = wm.macro_operators.add()
            op_obj.name = operator.get_rna_type().name
            op_obj.operator_id = operator.idname_py()

def unregister():
    bpy.app.handlers.load_post.remove(refresh_operators)

    for attr in collection_properties:
        delattr(bpy.types.WindowManager, attr)
        delattr(bpy.types.WindowManager, f"{attr}_index")

    del bpy.types.WindowManager.macro_name

    for cls in reversed(properties + operators):
        bpy.utils.unregister_class(cls)
