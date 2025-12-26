from dataclasses import dataclass
from typing import Callable


@dataclass
class ExportMeta:
    func: Callable
    py_name: str
    wit_name: str


@dataclass
class ImportMeta:
    func: Callable
    py_name: str
    wit_name: str
    interface: str


@dataclass
class World:
    name: str
    exports: list[ExportMeta] = []
    imports: list[ImportMeta] = []


class Registry:
    def __init__(self):
        self._worlds: dict[str, World] = {}

    def ensure_world(self, name: str) -> World:
        if name not in self._worlds:
            self._worlds[name] = World(name=name)
        return self._worlds[name]

    def get_world(self, name: str) -> World:
        if name not in self._worlds:
            raise ValueError(f"World '{name}' is not defined")
        return self._worlds[name]

    def add_export(self, world_name: str, meta: ExportMeta):
        self.ensure_world(world_name).exports.append(meta)

    def add_import(self, world_name: str, meta: ImportMeta):
        self.ensure_world(world_name).imports.append(meta)


global_registry = Registry()
