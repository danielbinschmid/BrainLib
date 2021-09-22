from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing import Optional, List, Dict
import brainlib.vsa as vsa
from brainlib.vsa import InternalVectorRef


class VSAPlugin(ABC):
    """Plugin for a VSA

    VSAPlugins are typically used to extend the functionality of a
    specific VSA, in a VSAImplementation independent way.
    This is for example used to implement associative stores.
    A VSAImplementation can provide an internal implementation for a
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
