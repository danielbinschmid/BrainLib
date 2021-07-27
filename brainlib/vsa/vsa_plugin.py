from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing import Optional
import brainlib.vsa as vsa


class VSAPlugin(ABC):
    """Plugin for a VSA

    VSAPlugins are typically used to extend the functionality of a
    specific VSA, in a VSAImplementation independent way.
    This is for example used to implement associative stores.
    A VSAImplementation can provide a internal implementation for a
    VSAPlugin, however external implementations are also possible.
    """

    config: VSAPluginConfig
    """The config associated with this VSAPlugin"""

    def __init__(self, config: VSAPluginConfig):
        """Create a new VSAPlugin

        Creates a new VSAPlugin with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        self.config = config

    @abstractmethod
    def __setstate__(self, state: VSAPluginData) -> None:
        """Initializes the plugin from a predefined VSAPluginData

        Args:
            state: The serializable internal state of the VSAPlugin
        """

    @abstractmethod
    def __getstate__(self) -> VSAPluginData:
        """Gets the state of the plugin

        Returns:
            A VSAPluginData containing the entire state of the VSAPlugin
        """


class VSAPluginDef(ABC):
    """Definition of a VSAPlugin

    Defines a VSAPlugin by defining the id of the plugin and the id of this
    specific implementation of the plugin.
    The :attr:`plugin_id` defines the behaviour of plugin, while the
    :attr:`plugin_implementation_id` defines a specific implementation.
    Multiple VSAPluginDefs may share the same :attr:`plugin_id`,
    while :attr:`plugin_implementation_id` has to be unique.
    Also defines a method to check if a VSAPlugin is supported by the available
    hardware, and if the config is supported.
    If the config is supported, the efficiency of the VSAPlugin for the
    config can be calculated, to choose from different implementations
    """

    plugin_id: Hashable
    """Id of the used plugin"""
    plugin_implementation_id: Hashable
    """Id of the implementation of the plugin. Different implementation should 
    show the same behaviour"""

    def __init__(self, plugin_id: Hashable, plugin_implementation_id: Hashable):
        self.plugin_id = plugin_id
        self.plugin_implementation_id = plugin_implementation_id

    @abstractmethod
    def is_hardware_supported(self) -> bool:
        """Checks if the implementation is supported by the hardware

        Some VSAPlugin implementations can require specific hardware,
        e.g. graphic cards, ASICs, etc.

        Returns:
            True if the VSAPlugin is supported by the available hardware
        """
        pass

    @abstractmethod
    def supports_config(self, config: VSAPluginConfig) -> bool:
        """Checks if the VSAPluginConfig is supported by the VSAPlugin implementation

        Args:
            config: The VSAPluginConfig to check if it is supported

        Returns:
            True if the VSAPluginConfig is supported
        """
        pass

    @abstractmethod
    def calc_efficiency(self, config: VSAPluginConfig, vsa: vsa.VSA) -> float:
        """Calculates the efficiency of a VSAPlugin implementation

        Calculates a relative efficiency of the VSAPlugin
        for the defined VSAPluginConfig. The higher the value, the more
        effective is the implementation. Can be used to automatically
        choose a VSAPlugin

        Args:
            config: The VSAPluginConfig to calculate the efficiency for
            vsa: The VSA that will use the VSAPlugin

        Returns:
            A calculated relative efficiency. The higher the value,
            the more effective is the implementation
        """
        pass

    @abstractmethod
    def create_plugin(self, config: VSAPluginConfig, vsa: vsa.VSA) -> VSAPlugin:
        """Create a VSAPlugin

        Creates a VSAPlugin based on the provided VSAPluginConfig

        Args:
            config: The VSAPluginConfig to create a VSAPlugin for
            vsa: The VSA that will use the plugin

        Returns:
            A newly created VSAPlugin
        """
        pass


@dataclass
class VSAPluginConfig:
    """Config for a VSAPlugin

    Configures a VSAPlugin by defining the id of the plugin.
    A specific VSAPlugin can also be enforced.
    Specific VSAPlugins can add more configuration by subclassing
    this class
    """

    plugin_id: Hashable
    """Id of the plugin that should be used"""
    force_implementation: Optional[Hashable] = None
    """If set, the specific implementation that must be used"""


@dataclass
class VSAPluginData:
    """Serializable data of a VSAPlugin

    Contains the used config
    """

    config: VSAPluginConfig
    """"Associated config which defines the plugin and other properties"""
