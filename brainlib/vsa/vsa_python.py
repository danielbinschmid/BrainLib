from __future__ import annotations
from typing import TypeVar
from .vsa_implementation import VSAImplementation
from .vsa_plugin import VSAPluginDef, VSAPlugin, VSAPluginConfig
from .vsa_plugin_registry import NoSupportedPluginImplementationException
from brainlib.dsl import DSLFunctionDef


T = TypeVar("T")


class VSAPythonImplementation(VSAImplementation[T]):
    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Every Python implementation needs to have a method named `dsl_function_` with `dsl_function_def`s name as a suffix,
        to support the specific DSLFunctionDef.

        Supported DSLFunctionDef are automatically collected.

        Args:
            dsl_function_def: The DSLFunctionDef to check support upon.

        Returns:
            True when support is given.
        """
        for atomic_dsl_function_def in dsl_function_def.composition_to_list():
            function_id = "dsl_function" + atomic_dsl_function_def.__name__
            if function_id not in dir(self):
                return False
        return True

    def supports_plugin(self, plugin_def: VSAPluginDef) -> bool:
        """Every Python implementation needs to have a method named `vsa_plugin_` with `plugin_def.plugin_id` as a suffix,
        to support the specific VSAPluginDef.

        Supported PluginDef are automatically collected.

        Args:
            plugin_def: The VSAPluginDef to check support upon.

        Returns:
            True when support is given.
        """
        plugin_id = "vsa_plugin" + plugin_def.plugin_id
        if plugin_id in dir(self):
            return True
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        plugin_id = "vsa_plugin" + config.plugin_id
        if plugin_id in dir(self):
            raise NoSupportedPluginImplementationException()
        # TODO: Improve to match expected behaviour.
        return VSAPlugin(config)
