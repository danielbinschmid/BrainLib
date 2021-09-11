from __future__ import annotations
from typing import TypeVar, List, Type, Optional, Dict, Any, Iterable
from collections.abc import Hashable
from abc import ABC, abstractmethod
from .vector_ref import InternalVectorRef
from .vsa_base import VSABase
from .vsa_plugin import VSAPlugin, VSAPluginConfig
import brainlib.vsa as brainlib_vsa
import brainlib.vsa.vector_ref as vector_ref
from brainlib.dsl import DSLFunctionDef
import uuid


TVector = TypeVar("TVector")
TUnnormalizedVector = TypeVar("TUnnormalizedVector")


class VSAImplementation(
    VSABase[TVector, TUnnormalizedVector, vector_ref.InternalVectorRef], ABC
):
    """Implementation of a VSA

    Defines the low-level behaviour of a VSA.
    The type of vector used by this VSAImplementation
    is defined by the generic type ``T``.
    This class should always be used in combination with a VSA
    Must be added to only one VSA! Undefined behaviour otherwise

    Inputs:
        T: The vector type used
    """

    config: brainlib_vsa.VSAConfig
    """The config of the associated VSA"""
    supports_int: bool = False
    """If True, ints can be used in DSL functions"""
    supports_float: bool = False
    """If True, floats can be used in DSL functions"""
    supports_bool: bool = False
    """If True, bools can be used in DSL functions"""
    supported_profilers: List[Hashable]
    """A list of supported profilers that can be enabled"""
    _vsa_implementation_id: str
    """Unique id for this VSAImplementation"""
    _vector_ref_id_counter: int = 0
    """Counter for the vector_ref_id"""
    vsa: Optional[brainlib_vsa.VSA] = None
    """VSA which owns this VSAImplementation, this is set my the VSA"""

    def __init__(self, config: brainlib_vsa.VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        self.config = config
        self.supported_profilers = []
        self._vsa_implementation_id = uuid.uuid4().hex

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if the provided DSLFunctionDef is supported recursively

        Behaviour:
            Utility function for checking composed support.
            Does not change fallback compilation mechanics.

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """
        composition = dsl_function_def.composition_to_list()
        if not all(
            type(atomic_dsl_function_def)
            in self.supported_atomic_dsl_function_def_types
            for atomic_dsl_function_def in composition
        ) or not all(
            all(
                self.supports_function(inner_atomic_dsl_function_def)
                for inner_atomic_dsl_function_def in atomic_dsl_function_def.inner_dsl_function_defs
            )
            for atomic_dsl_function_def in composition
            if atomic_dsl_function_def.inner_dsl_function_defs is not None
        ):
            return False
        return True

    @abstractmethod
    def supports_atomic_dsl_function_def(
        self, dsl_function_def: DSLFunctionDef
    ) -> bool:
        """Checks if certain atomic DSLFunctionDef is supported by implementation.

        Args:
            dsl_function_def: The DSLFunctionDef to check support upon.

        Returns:
            True, if supported.
        """

    def supports_plugin(self, plugin_def: VSAPluginConfig) -> bool:
        """Checks if a VSAPluginConfig is supported

        Checks if the provided VSAPluginConfig is supported.
        If true, create_plugin can be used to create the plugin

        Args:
            plugin_def: The VSAPluginConfig that is checked for support

        Returns:
            True if plugin_def is supported, otherwise False
        """
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        """Create a VSAPlugin

        Creates a VSAPlugin for the specified config.
        Must not be called if the plugin is not supported

        Args:
            config: The config which defines the plugin

        Returns:
            The created plugin

        Raises:
            PluginNotSupportedError: If the plugin is not supported
        """
        raise PluginNotSupportedError(f"The plugin {config.plugin_id} is not supported")

    @abstractmethod
    def start_profiling(self, *profilers: Hashable) -> None:
        """Starts profiling

        Starts profiling of specified profilers.
        Profiling continues until :func:`~brainlib.vsa.VSA.end_profiling`
        has been called

        Args:
            profilers: The id of the profilers to profile
        """

    @abstractmethod
    def end_profiling(self) -> Dict[Hashable, Any]:
        """Ends all profiling

        Ends all profiling and returns the collected results

        Returns:
            The results of all profilers that were previously
            started by profiler
        """

    def next_vector_ref(self, unnormalized: bool) -> InternalVectorRef:
        """Gets a new InternalVectorRef with a new id

        Args:
            unnormalized: True if the vector this InternalVectorRef will be used for
                is unnormalized, otherwise false

        Returns:
             A new InternalVectorRef with a new unique id
        """
        self._vector_ref_id_counter += 1
        return InternalVectorRef(
            (self._vsa_implementation_id, self._vector_ref_id_counter),
            unnormalized,
            self,
        )


class PluginNotSupportedError(Exception):
    "Raised if a plugin cannot be created as it is not supported"
