import bpy  # type: ignore
import json
from pathlib import Path

def get_storage_path():
    package = __package__.rsplit(".", 1)[0]

    directory = bpy.utils.extension_path_user(package, create=True)
    return Path(directory) / "macros.json"

def save_macros_json(wm):
    data = [macro.to_dict() for macro in wm.macro_macros]

    path = get_storage_path()
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=4), encoding="utf-8")
    temp.replace(path)

def load_macros_json():
    path = get_storage_path()

    if not path.exists():
        return []

    return json.loads(path.read_text(encoding="utf-8"))