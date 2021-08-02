from __future__ import annotations
from typing import TypeVar, List, Optional, Dict, Any
from dataclasses import dataclass
from collections.abc import Hashable
from .vsa_base import VSABase
from .vsa_implementation import VSAImplementation
from .vector_ref import VectorRef
from .vsa_plugin_registry import VSAPluginRegistry
from .vsa_plugin import VSAPluginConfig, VSAPlugin, VSAPluginData
from .dsl_function_registry import DSLFunctionRegistry
from ..dsl import DSLFunctionDef, DSLFunction


T = TypeVar("T")


class VSA(VSABase[T]):
    """Implementation of a Vector Symbolic Architecture

    A VSA is an implementation of a Vector Symbolic Architecture an can be used to
    perform Hyperdimensional Computing (HDC). The type of vector used by the specific VSA
    is defined by the generic type ``T``, methods to import and export vectors are
    provided.
    If a vector is imported, a VectorRef is returned, the vector is internally saved
    until the vector is deleted using :func:`~brainlib.lowlevel.vsa.VSABase.delete_vector`.
    HDC methods are executed by first compiling a DSLFunction using
    :func:`~brainlib.lowlevel.vsa.VSABase.compile`, and then calling the returned function.
    All HDC functionality is implemented by the provided VSAImplementation

    Inputs:
        T: The vector type used
    """

    _vsa_plugin_registry: VSAPluginRegistry
    """Registry used to create plugins"""
    _implementation: VSAImplementation
    """Implementation used to execute DSL functions"""
    config: VSAConfig
    """Config of this VSA"""
    plugins: List[VSAPlugin]
    """Plugins known to this VSA"""
    _dsl_function_registry: DSLFunctionRegistry
    """The associated function registry for fallback implementations"""

    def __init__(
        self,
        vsa_plugin_registry: VSAPluginRegistry,
        config: VSAConfig,
        dsl_function_registry: DSLFunctionRegistry = None,
        data: Optional[VSAData] = None,
    ):
        """Create new VSA with defined implementation

        Creates a new VSA with a defined implementation, config and data

        Args:
            implementation: The VSAImplementation used to perform Hyperdimensional Computing
            config: Defines vector length and other HDC properties
            data: Serialized data of a VSA, including vectors and HDC stores
            dsl_function_registry: The associated function registry for fallback implementations
        """

        self._vsa_plugin_registry = vsa_plugin_registry
        self.config = config
        self._implementation = vsa_plugin_registry.create_implementation(config)
        self.plugins = []
        self._dsl_function_registry = dsl_function_registry
        if data is not None:
            self.__setstate__(data)

    @property
    def supported_profilers(self) -> List[Hashable]:
        return self._implementation.supported_profilers

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        return self._dsl_function_registry.compile(dsl_function_def)

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        return self._dsl_function_registry.supports_function(dsl_function_def)

    def import_vector(self, vector: T) -> VectorRef:
        return self._implementation.import_vector(vector)

    def export_vector(self, vector_ref: VectorRef) -> T:
        return self._implementation.export_vector(vector_ref)

    def delete_vector(self, vector_ref: VectorRef) -> None:
        self._implementation.delete_vector(vector_ref)

    def start_profiling(self, *profilers: Hashable) -> None:
        self._implementation.start_profiling(*profilers)

    def end_profiling(self) -> Dict[Hashable, Any]:
        return self._implementation.end_profiling()

    def create_plugin(
        self, config: VSAPluginConfig, data: Optional[VSAPluginData] = None
    ) -> VSAPlugin:
        """Create a VSAPlugin

        Creates a VSAPlugin based on the provided config.
        If data is provided, the newly created plugin is initalized, too.
        The returned plugin is registered internally.
        If the config does not enforce a specific implementation,
        it is first check if self._implementation provides an implementation.
        Otherwise, the VSAPluginRegistry is used to create a new plugin

        Args:
            config: The config which defines the plugin
            data: If provided used to initialize the created plugin

        Returns:
            The created VSAPlugin

        Raises:
            Exception: If no implementation for the plugin is available
        """

        if (
            config.force_implementation is None
            and self._implementation.supports_plugin(config)
        ):
            plugin = self._implementation.create_plugin(config)
        else:
            plugin = self._vsa_plugin_registry.create_plugin(config, self)
        if data is not None:
            plugin.__setstate__(data)
        self.plugins.append(plugin)
        return plugin

    def __setstate__(self, state: VSAData) -> None:
        """Initializes the VSA from a predefined VSAData

        Also imports the plugins

        Args:
            state: The serializable internal state of the VSA

        Raises:
            ConfigConflictException: If this VSA has a different config than the provided state
            HasPluginsException: If this VSA already has plugins
        """
        if state.config != self.config:
            raise ConfigConflictException(
                "The config associated with the provided state does not match "
                + "the config of this VSA. Please Provide a VSAData with the correct config."
            )
        if len(self.plugins) > 0:
            raise HasPluginsException(
                "Optional data argument cannot be applied due to already existent plugins."
            )
        for plugin_data in state.plugins:
            plugin = self._vsa_plugin_registry.create_plugin(plugin_data.config, self)
            plugin.__setstate__(plugin_data)
            self.plugins.append(plugin)

    def __getstate__(self) -> VSAData:
        """Gets the state of the VSA

        Returns:
            A VSAData which also includes the state of all plugins
        """
        return VSAData(
            config=self.config,
            plugins=[plugin.__getstate__() for plugin in self.plugins],
        )


class ConfigConflictException(Exception):
    """Thrown to indicate that the config of the provided state does not match the config of the VSA"""


class HasPluginsException(Exception):
    """Thrown to indicate that __setstate__ cannot be called due to existing plugins"""


@dataclass
class VSAConfig:
    """Config for a VSA

    Configures a VSA by defining the id of the VSA
    and the length of the vector. A specific VSAImplementation
    can also be enforced.
    Specific VSAs can add more configuration parameters by subclassing
    this class
    """

    vsa_id: Hashable
    """Id of the VSA that should be used"""
    vector_length: int
    """Length of hyperdimensional vectors"""
    force_implementation: Optional[Hashable] = None
    """If set, that implementation must be used"""


@dataclass
class VSAData:
    """Serializable data of a VSA

    Contains the used config, and all vectors and stores.
    Can be used to create a new VSA
    """

    config: VSAConfig
    """Associated config which defines the VSA, vector length and other properties"""
    plugins: List[VSAPluginData]
    """Data for plugins of the VSA"""
