from typing import Callable, NewType, Optional

from core import ExportMeta, ImportMeta, global_registry

u32 = NewType("u32", int)
s32 = NewType("s32", int)
f32 = NewType("f32", int)
f64 = NewType("f64", int)


def export(world: str = "default", name: Optional[str] = None) -> Callable:
    """A decorator that marks a Python function as a wit function export"""

    def decorator(func: Callable) -> Callable:
        meta = ExportMeta(
            func=func, py_name=func.__name__, wit_name=name or func.__name__
        )
        global_registry.add_export(world_name=world, meta=meta)
        return func

    return decorator


def import_func(
    interface: str, world: str = "default", name: Optional[str] = None
) -> Callable:
    """Decorator to mark a Python function as a WASM import"""

    def decorator(func: Callable) -> Callable:
        default_name = interface.split("/")[-1]
        meta = ImportMeta(
            func=func,
            py_name=func.__name__,
            wit_name=name or default_name,
            interface=interface,
        )
        global_registry.add_import(world_name=world, meta=meta)
        setattr(func, "_is_import_mock", True)
        return func

    return decorator
