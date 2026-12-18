import bpy  # type: ignore
from .category import MACROIT_PT_main, MACROIT_UL_operators, MACROIT_UL_cur_ops, MACROIT_UL_macros


classes = (
    MACROIT_PT_main,
    MACROIT_UL_operators,
    MACROIT_UL_cur_ops,
    MACROIT_UL_macros,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)