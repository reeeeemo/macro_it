# pyright: reportInvalidTypeForm=false

import bpy  # type: ignore
from typing import Callable

class MACROIT_PG_binding(bpy.types.PropertyGroup):
    key: bpy.props.StringProperty(default="NONE")
    ctrl: bpy.props.BoolProperty(default=False)
    shift: bpy.props.BoolProperty(default=False)
    alt: bpy.props.BoolProperty(default=False)
    oskey: bpy.props.BoolProperty(default=False)

    def display_name(self):
        if self.key == "NONE":
            return "----"

        all_mods = [(self.ctrl, "Ctrl"), (self.shift, "Shift"), (self.alt, "Alt"), (self.oskey, "OSKey")]
        modifiers = []
        for flag, _str in all_mods:
            if flag:
                modifiers.append(_str)
        return " + ".join([*modifiers, self.key])

    def to_dict(self):
        return {
            "key": self.key,
            "ctrl": self.ctrl,
            "shift": self.shift,
            "alt": self.alt,
            "oskey": self.oskey
        }

class MACROIT_PG_operator(bpy.types.PropertyGroup):
    name: bpy.props.StringProperty(name="Name")
    operator_id: bpy.props.StringProperty(name="Operator ID")

class MACROIT_PG_macro(bpy.types.PropertyGroup):
    name: bpy.props.StringProperty(name="Name")

    identifier: bpy.props.StringProperty()
    binding: bpy.props.PointerProperty(type=MACROIT_PG_binding)

    operators: bpy.props.CollectionProperty(
        type=MACROIT_PG_operator
    )

    def to_dict(self):
        return {
            "name": self.name,
            "identifier": self.identifier,
            "binding": self.binding.to_dict(),
            "operators": [
                {
                    "name": op.name,
                    "operator_id": op.operator_id
                }
                for op in self.operators
            ]
        }

    def from_dict(self, data):
        self.name = data.get("name")
        self.identifier = data.get("identifier")

        for k, v in data.get("binding", {}).items():
            setattr(self.binding, k, v)

        self.operators.clear()
        for source in data.get("operators"):
            op = self.operators.add()
            op.name = source.get("name")
            op.operator_id = source.get("operator_id")