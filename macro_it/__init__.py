from . import ui
from . import core

def register():
    ui.register()
    core.register()

def unregister():
    ui.unregister()
    core.unregister()