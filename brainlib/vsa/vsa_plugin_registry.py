from typing import Dict, List
from .vsa_implementation import VSAImplementationDef

class VSAPluginRegistry:
    implementation_defs: Dict[Hashable, VSAImplementationDef]
    implementation_defs_per_vsa: Dict[Hashable, List[VSAImplementationDef]]
    plugin_defs: Dict[Hashable, VSAPluginDef]
    plugin_defs_per_plugin: Dict[Hashable, List[VSAPluginDef]]

    def __init__(self):
        pass

    def register_implementation(self, implementation_def: VSAImplementationDef) -> NoReturn:
        pass

    def register_plugin(self, plugin_def: VSAPluginDef) -> NoReturn:
        pass

    def create_implementation(self, config: VSAConfig, vsa: VSA) -> VSAImplementation:
        pass

    def create_plugin(self, config: VSAPluginConfig, vsa: VSA) -> VSAPlugin:
        pass