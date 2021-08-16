from __future__ import annotations
from typing import TypeVar, Generic, Optional, List
from collections.abc import Hashable
from abc import ABC, abstractmethod
from .vsa_base import VSABase
from .vsa_plugin import VSAPlugin, VSAPluginConfig, VSAPluginDef
import brainlib.vsa as vsa
from brainlib.dsl import DSLFunctionDef


T = TypeVar("T")


class VSAImplementation(VSABase[T]):
    """Implementaiton of a VSA

    Defines the low-level behaviour of a VSA.
    The type of vector used by this VSAImplementation
    is defined by the generic type ``T``.
    This class should always be used in combination with a VSA

    Inputs:
        T: The vector type used
    """

    config: vsa.VSAConfig
    """The config of the associated VSA"""
    supports_int: bool = False
    """If True, ints can be used in DSL functions"""
    supports_float: bool = False
    """If True, floats can be used in DSL functions"""
    supports_bool: bool = False
    """If True, bools can be used in DSL functions"""
    supported_profilers: List[Hashable]
    """A list of supported profilers that can be enabled"""
    supported_atomic_dsl_function_def_types: List[Type[DSLFunctionDef]]
    """A list of supported atomic DSLFunctionDef"""

    def __init__(self, config: vsa.VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        self.config = config
        self.supported_profilers = []

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if the provided DSLFunctionDef is supported

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """
        composition = dsl_function_def.composition_to_list()
        if not all(
            [
                type(atomic_dsl_function_def)
                in self.supported_atomic_dsl_function_def_types
                for atomic_dsl_function_def in composition
            ]
        ):
            return False

    @abstractmethod
    def supports_plugin(self, plugin_def: VSAPluginDef) -> bool:
        """Checks if a VSAPluginDef is supported

        Checks if the provided VSAPluginDef is supported.
        If true, create_plugin can be used to create the plugin

        Args:
            plugin_def: The VSAPluginDef that is checked for support

        Returns:
            True if plugin_def is supported, otherwise False
        """

    @abstractmethod
    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        """Create a VSAPlugin

        Creates a VSAPlugin for the specified config.
        Must not be called if the plugin is not supported

        Args:
            config: The config which defines the plugin

        Returns:
            The created plugin
        """


class VSAImplementationDef(ABC):
    """Definition for a VSAImplementation

    Defines a VSAImplementation by defining the id of the implementation
    and the list of supported VSAs.
    Also defines a method to check if the VSAImplementation is supported
    by the available hardware, and if the config is supported.
    If the config is supported, the efficiency of the VSAImplementation for the
    config can be calculated, to choose from different implementations.
    Additionally, a method to create a new instance of the VSAImplementation
    is provided.
    """

    implementation_id: Hashable
    """Id of the implementation"""
    vsa_id: Hashable
    """Id of VSA that the implementation supports"""

    def __init__(self, vsa_id: Hashable, implementation_id: Hashable):
        """Initializes vsa_id and implementation_id

        Args:
            vsa_id: The id of the supported VSA
            implementation_id: The id of the created VSAImplementation
        """
        self.vsa_id = vsa_id
        self.implementation_id = implementation_id

    @abstractmethod
    def is_hardware_supported(self) -> bool:
        """Checks if the implementation is supported by the hardware

        Some VSAImplementations can require specific hardware, e.g.
        graphic cards, ASICs, etc.

        Returns:
            True if the VSAImplementation is supported by the available hardware
        """

    @abstractmethod
    def supports_config(self, vsa_config: vsa.VSAConfig) -> bool:
        """Checks if the VSAConfig is supported by the VSAImplementation

        Args:
            vsa_config: The VSAConfig to check if it is supported

        Returns:
            True if the VSAConfig is supported
        """

    @abstractmethod
    def calc_efficiency(self, vsa_config: vsa.VSAConfig) -> float:
        """Calculates the efficiency of a VSAConfig

        Calculates a relative efficiency of the VSAImplementation
        for the defined VSAConfig. The higher the value, the more
        effective is the implementation. Can be used to automatically
        choose a VSAImplementation

        Args:
            vsa_config: The VSAConfig to calculate the efficiency for

        Returns:
            A calculated relative efficiency. The higher the value,
                the more effective is the implementation
        """

    @abstractmethod
    def create_implementation(self, vsa_config: vsa.VSAConfig) -> VSAImplementation:
        """Create a VSAImplementation

        Creates a VSAImplementation based on the provided VSAConfig

        Args:
            vsa_config: The VSAConfig to create a VSAImplementation for

        Returns:
            A newly created VSAImplementation
        """
