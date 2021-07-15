from __future__ import annotations
from typing import Dict, List
from collections import defaultdict
from collections.abc import Hashable
from .vsa_implementation import VSAImplementationDef
from .vsa_plugin import VSAPluginDef, VSAPluginConfig, VSAPlugin


class VSAPluginRegistry:
    """Registry for VSA plugins and implementations

    VSAImplementations and VSAPlugins can be registered and created for a specific
    config.
    """

    implementation_defs: Dict[Hashable, VSAImplementationDef]
    """Lookup table for VSAImplementationDefs"""
    implementation_defs_per_vsa: defaultdict[Hashable, List[VSAImplementationDef]]
    """Lookup table for VSAImplementationDefs by VSA"""
    plugin_defs: Dict[Hashable, VSAPluginDef]
    """Lookup table for VSAPluginDefs"""
    plugin_defs_per_plugin: defaultdict[Hashable, List[VSAPluginDef]]
    """Lookup table for VSAPluginDefs by VSAPlugin"""

    def __init__(self):
        """Creates a new VSAPluginRegistry"""

        self.implementation_defs = {}
        self.implementation_defs_per_vsa = defaultdict(list)
        self.plugin_defs = {}
        self.plugin_defs_per_plugin = defaultdict(list)

    def register_implementation(
        self, implementation_def: VSAImplementationDef
    ) -> NoReturn:
        """Register a VSAImplementation

        Registers a VSAImplementation for all supported VSAs

        Args:
            implementation_deg: Definition for the VSAImplementation to register
        """
        self.implementation_def[
            implementation_def.implementation_id
        ] = implementation_def
        for vsa_id in implementation_def.supported_vsa_ids:
            self.implementation_defs_per_vsa[vsa_id].append(implementation_def)

    def register_plugin(self, plugin_def: VSAPluginDef) -> NoReturn:
        """Registers a VSAPlugin

        Args:
            plugin_def: Definition fo rthe VSAPlugin to register
        """
        self.plugin_defs[plugin_def.plugin_id] = plugin_def
        # TODO

    def create_implementation(self, config: VSAConfig) -> VSAImplementation:
        """Creates a new VSAImplementation

        If a specific implementation is forced, instanciates that enforced
        VSAImplementation.
        Otherwise filters all VSAImplementations for the specified VSA for hardware and
        config support and creates an instance of the most efficient one

        Args:
            config: The VSAConfig that must be used to create the VSAImplementation
            vsa: The VSA the VSAImplementation is created for

        Returns:
            The newly created VSAImplementation

        Raises:
            Exception: If The enforced implementation is not registered or no
                sutable implementation was found
        """

        if config.force_implementation is not None:
            if config.force_implementation not in self.implementation_defs:
                raise Exception("Forced implementation is not registered")
            implementation_def = self.implementation_defs[config.force_implementation]
        else:
            supported_defs = [
                implementation_def
                for implementation_def in self.implementation_defs_per_vsa[
                    config.vsa_id
                ]
                if implementation_def.is_hardware_supported()
                and implementation_def.supports_config(config)
            ]
            if len(supported_defs) == 0:
                raise Exception("No supported VSAImplementation")
            supported_defs.sort(
                key=lambda implementation_def: implementation_def.calc_efficiency(
                    config
                )
            )
            implementation_def = supported_defs[-1]
        return implementation_def.create_implementation(config)

    def create_plugin(self, config: VSAPluginConfig, vsa: VSA) -> VSAPlugin:
        pass
