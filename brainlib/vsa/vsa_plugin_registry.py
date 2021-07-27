from __future__ import annotations
from typing import Dict, List
from collections import defaultdict
from collections.abc import Hashable
from .vsa_implementation import VSAImplementationDef, VSAImplementation
from .vsa_plugin import VSAPluginDef, VSAPluginConfig, VSAPlugin
import brainlib.vsa as vsa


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

    def register_implementation(self, implementation_def: VSAImplementationDef) -> None:
        """Register a VSAImplementation

        Registers a VSAImplementation for all supported VSAs

        Args:
            implementation_deg: Definition for the VSAImplementation to register
        """

        if implementation_def.implementation_id in self.implementation_defs:
            raise Exception("Implementation with the same id already exists")

        self.implementation_defs[
            implementation_def.implementation_id
        ] = implementation_def
        self.implementation_defs_per_vsa[implementation_def.vsa_id].append(
            implementation_def
        )

    def register_plugin(self, plugin_def: VSAPluginDef) -> None:
        """Registers a VSAPlugin

        Args:
            plugin_def: Definition fo rthe VSAPlugin to register
        """

        if plugin_def.plugin_implementation_id in self.plugin_defs:
            raise Exception(
                "Plugin with the same plugin_implementation_id already exists"
            )

        self.plugin_defs[plugin_def.plugin_implementation_id] = plugin_def
        self.plugin_defs_per_plugin[plugin_def.plugin_id].append(plugin_def)

    def create_implementation(self, config: vsa.VSAConfig) -> VSAImplementation:
        """Creates a new VSAImplementation

        If a specific implementation is forced, creates the enforced
        VSAImplementation.
        Otherwise filters all VSAImplementations for the specified VSA for hardware and
        config support and creates an instance of the most efficient one

        Args:
            config: The VSAConfig that must be used to create the VSAImplementation

        Returns:
            The newly created VSAImplementation

        Raises:
            Exception: If the enforced implementation is not registered or no
                suitable implementation was found
        """

        if config.force_implementation is not None:
            if config.force_implementation not in self.implementation_defs:
                raise Exception("Forced implementation is not registered")
            implementation_def = self.implementation_defs[config.force_implementation]
            if not implementation_def.is_hardware_supported():
                raise Exception("Forced implementation is not hardware supported")
            if not implementation_def.supports_config(config):
                raise Exception("Forced implementation does not support config")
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

    def create_plugin(self, config: VSAPluginConfig, vsa: vsa.VSA) -> VSAPlugin:
        """Creates a new VSAPlugin

        If a specific implementation is forced, creates the enforced
        VSAPlugin implementation.
        Otherwise filters all VSAPlugins with the specificed plugin_id
        for hardware and config support and creates the most efficient one

        Args:
            config: The VSAPluginConfig that define the plugin
            vsa: The VSA that uses the plugin

        Returns:
            The newly created VSAPlugin

        Raises:
            Exception: If the enforced implementation is not registered or no
                suitable implementation was found
        """

        if config.force_implementation is not None:
            if config.force_implementation not in self.plugin_defs:
                raise Exception("Forced plugin implementation is not registered")
            plugin_def = self.plugin_defs[config.force_implementation]
            if not plugin_def.is_hardware_supported():
                raise Exception("Forced plugin is not hardware supported")
            if not plugin_def.supports_config(config):
                raise Exception("Forced plugin does not support config")
        else:
            supported_defs = [
                plugin_def
                for plugin_def in self.plugin_defs_per_plugin[config.plugin_id]
                if plugin_def.is_hardware_supported()
                and plugin_def.supports_config(config)
            ]
            if len(supported_defs) == 0:
                raise Exception("No supported VSAPlugin implementations")
            supported_defs.sort(
                key=lambda plugin_def: plugin_def.calc_efficiency(config, vsa)
            )
            plugin_def = supported_defs[-1]
        return plugin_def.create_plugin(config, vsa)
