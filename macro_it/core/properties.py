# pyright: reportInvalidTypeForm=false

import bpy  # type: ignore
from typing import Callable

class MACROIT_PG_operator(bpy.types.PropertyGroup):
    name: bpy.props.StringProperty(name="Name")
    operator_id: bpy.props.StringProperty(name="Operator ID")