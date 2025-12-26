import inspect
from dataclasses import is_dataclass
from typing import Any, get_args, get_origin

from .core import World


def get_wit_types(py_type: Any, dataclass_records: set) -> str:
    """Recursively maps Python types to WIT types."""
    if hasattr(py_type, "__supertype__"):
        return py_type.__name__

    if get_origin(py_type) is list:
        inner = get_args(py_type)[0]
        return f"list<{get_wit_types(inner, dataclass_records)}>"

    if is_dataclass(py_type) and isinstance(py_type, type):
        dataclass_records.add(py_type)
        return py_type.__name__

    mapping = {
        "u32": "u32",
        "s32": "s32",
        "int": "s32",
        "float32": "float32",
        "float64": "float64",
        "float": "float64",
        "str": "string",
        "bool": "bool",
        "NoneType": "result",
    }

    name = getattr(py_type, "__name__", str(py_type))
    return mapping.get(name, "u32")


def generate_wit_records(cls) -> str:
    fields = []
    for name, py_type in inspect.get_annotations(cls).items():
        wit_type = get_wit_types(py_type, set())
        fields.append(f"{name}: {wit_type}")
    return f"  record {cls.__name__} {{\n    {', '.join(fields)}\n  }}"


def create_wit(world: World, pkg_name: str) -> str:
    lines = [f"package {pkg_name};", "", f"world {world.name} {{"]
    # dataclasses
    py_records = set()
    func_definitions = []

    for export in world.exports:
        py_signature = inspect.signature(export.func)
        wit_parameters = [
            f"{param_name}: {get_wit_types(param.annotation, py_records)}"
            for param_name, param in py_signature.parameters.items()
        ]
        return_def = get_wit_types(py_signature.return_annotation, py_records)
        func_definitions.append(
            f"  export {export.wit_name}: func({', '.join(wit_parameters)}) -> {return_def};"
        )

    for imp in world.imports:
        lines.append(f"  import {imp.interface};")

    for record in py_records:
        lines.append(generate_wit_records(record))

    lines.append("\n")
    lines.extend(func_definitions)
    lines.append("}")
    return "\n".join(lines)


def create_python_shim(world: World, user_module: str, wit_pkg: str) -> str:
    binding_pkg = wit_pkg.split(":")[0] + "." + wit_pkg.split(":")[1]
    wiring = []
    for imp in world.imports:
        parts = imp.interface.split("/")
        ns = parts[0].replace(":", "_")

        mod = f"{ns}.{parts[1]}" if len(parts) > 1 else ns
        wiring.append(
            f"guest_code.{imp.py_name} = my_world.imports.{mod}.{imp.wit_name}"
        )

    methods = []
    for exp in world.exports:
        methods.append(f"""
    def {exp.wit_name}(self, *args, **kwargs):
        return user_code.{exp.py_name}(*args, **kwargs)
        """)

    return f"""
import {user_module} as user_code
from {binding_pkg} import {world.name} as my_world

class Component(my_world.{world.name.capitalize()}):
    def __init__(self):
        {"".join(wiring) if wiring else "pass"}

    {"".join(methods)}

def run(world):
    return Component()
"""
