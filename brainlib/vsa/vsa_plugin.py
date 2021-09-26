from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Optional

from brainlib.dsl import DSLFunctionDef, DSLType
from brainlib.vsa import InternalVectorRef


class VSAPlugin(ABC):
    """Plugin for a VSA

    VSAPlugins are typically used to extend the functionality of a
    specific VSA, in a VSAImplementation independent way.
    This is for example used to implement associative stores.
    A VSAImplementation can provide an internal implementation for a
    VSAPlugin, however external implementations are also possible.
    Must be serializable
    """

    config: VSAPluginConfig
    """The config associated with this VSAPlugin"""
    id: Hashable
    """The unique identifier used for serialization"""

    def __init__(self, id_: Hashable, config: VSAPluginConfig):
        """Create a new VSAPlugin

        Creates a new VSAPlugin with a predefined config

        Args:
            id_: Id used for serialization
            config: The VSAPluginConfig of this plugin
        """

        self.id = id_
        self.config = config


class VSAPluginImplementation(VSAPlugin, ABC):
    """Internal implementation of a plugin"""

    @abstractmethod
    def setstate(
        self, state: VSAPluginData, vector_refs: Dict[Hashable, InternalVectorRef]
    ) -> None:
        """Initializes the plugin from a predefined VSAPluginData

        Args:
            state: The serializable internal state of the VSAPlugin
            vector_refs: InternalVectorRefs that may be used by this VSAPlugin
                Must include all InternalVectorRefs returned by get_vectors before serialization
        """

    @abstractmethod
    def getstate(self) -> VSAPluginData:
        """Gets the state of the plugin

        Returns:
            A VSAPluginData containing the entire state of the VSAPlugin
        """

    @abstractmethod
    def get_vectors(self) -> List[InternalVectorRef]:
        """Gets all vectors this plugin internally saves
        It is guaranteed that these"""

    @abstractmethod
    def get_plugin(self) -> VSAPlugin:
        """Gets a plugin that represents this VSAPluginImplementation

        Must not return just this VSAPluginImplementation

        Returns:
            The created plugin
        """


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


@dataclass
class VSAPluginData:
    """Serializable data of a VSAPlugin

    Contains the used config
    """

    id: Hashable
    """The unique identifier used for serialization"""
    config: VSAPluginConfig
    """"Associated config which defines the plugin and other properties"""


class PluginDSLFunctionDef(DSLFunctionDef):
    """DSLFunctionDef that is associated with a plugin"""

    plugin: VSAPlugin
    """Associated store"""

    def __init__(
        self,
        plugin: VSAPlugin,
        io_configurations: List[Tuple[DSLType, DSLType]],
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new _StoreDSLFunction

        Args:
            plugin: Associated VSAPlugin
            io_configurations: List of `io_configurations`.
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(io_configurations, input_argument, None)
        self.plugin = plugin
