from __future__ import annotations
from typing import TypeVar, List, Optional, Dict, Any, Callable, Tuple
from dataclasses import dataclass
from collections.abc import Hashable
from .vsa_base import VSABase
from .vsa_implementation import VSAImplementation
from .vector_ref import VectorRef, InternalVectorRef
from .vsa_plugin import VSAPluginConfig, VSAPlugin, VSAPluginData
from .dsl_function_registry import DSLFunctionRegistry, DSLCoreFunctionRegistry
from ..dsl import DSLFunctionDef, DSLFunction
from weakref import WeakValueDictionary


T = TypeVar("T")


class VSA(VSABase[T, VectorRef]):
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

    implementations: List[VSAImplementation]
    """Implementation used to execute DSL functions"""
    config: VSAConfig
    """Config of this VSA"""
    plugins: List[VSAPlugin]
    """Plugins known to this VSA"""
    dsl_function_registry: DSLFunctionRegistry
    """The associated function registry for fallback implementations"""
    _internal_vector_ref_lookup: Dict[Hashable, InternalVectorRef]
    """Lookup from VectorRef id to internal VectorRef"""
    _vector_ref_lookup: WeakValueDictionary[Hashable, VectorRef]

    def __init__(
        self,
        implementations: List[VSAImplementation],
        config: VSAConfig,
        dsl_core_function_registry: DSLCoreFunctionRegistry = None,
        data: Optional[VSAData] = None,
    ):
        """Create new VSA with defined implementation
        Creates a new VSA with a defined implementation, config and data

        Args:
            implementations: The VSAImplementation used to perform Hyperdimensional Computing
            config: Defines vector length and other HDC properties
            data: Serialized data of a VSA, including vectors and HDC stores

        Raises:
            VSAImplementationHasVSAError: If any of the provided VSAImplementations
                already has a VSA
        """

        for implementation in implementations:
            if implementation.vsa is None:
                implementation.vsa = self
            else:
                raise VSAImplementationHasVSAError(
                    f"{implementation} already has a VSA"
                )
        self.config = config
        self.implementations = implementations
        self.plugins = []
        self.dsl_function_registry = DSLFunctionRegistry(dsl_core_function_registry)
        self.dsl_function_registry.vsa = self
        self._vector_ref_lookup = WeakValueDictionary()
        self._internal_vector_ref_lookup = {}

        if data is not None:
            self.__setstate__(data)

    @property
    def supported_profilers(self, index: int = 0) -> List[Hashable]:
        return self.implementations[index].supported_profilers

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        return self.dsl_function_registry.compile(dsl_function_def)

    def _dsl_function_wrapper(self, dsl_function: DSLFunction) -> DSLFunction:
        """Replaces input VectorRefs with their internal counterpart
        and replaces output InternalVectorRefs with their non-internal counterpart

        Args:
            dsl_function: The function which is escaped

        Returns:
            A new created function including the escapes
        """

    def _escape_internal(self, internal: Any) -> Any:
        """Escapes an internal object

        Args:
            internal: The object to escape

        Returns:
            The escaped object, has the same structure, except for replaced InternalVectorRefs
        """

        if isinstance(internal, list):
            return self._escape_internal_list(internal)
        elif isinstance(internal, tuple):
            return self._escape_internal_tuple(internal)
        elif isinstance(internal, InternalVectorRef):
            return self._escape_internal_vector(internal)
        else:
            return internal

    def _escape_internal_list(self, internal_list: List[Any]) -> List[Any]:
        """Escapes an internal list

        Args:
            internal_list: The list to escape

        Returns:
            The escaped list, has the same structure, except for replaced InternalVectorRefs
        """

        return [self._escape_internal(list_element) for list_element in internal_list]

    def _escape_internal_tuple(self, internal_tuple: Tuple[Any, ...]) -> Tuple[Any, ...]:
        """Escapes an internal tuple

        Args:
            internal_tuple: The tuple to escape

        Returns:
            The escaped tuple, has the same structure, except for replaced InternalVectorRefs
        """

        return tuple(self._escape_internal(tuple_element) for tuple_element in internal_tuple)

    def _escape_internal_vector(self, internal_vector: InternalVectorRef) -> VectorRef:
        """Escapes an InternalVectorRef

        Args:
            internal_vector: The InternalVectorRef to escape

        Returns:
            A VectorRef representing the InternalVectorRef
        """

        vector_ref = self._vector_ref_lookup.get(internal_vector.id)
        if vector_ref is None:


    def _escape_external(self, external: Any) -> Any:
        pass

    def _escape_external_list(self, external_list: List[Any]) -> List[Any]:
        pass

    def _escape_external_tuple(self, external_tuple: Tuple[Any, ...]) -> Tuple[Any, ...]:
        pass

    def _escape_external_vector(self, external_vector: VectorRef) -> InternalVectorRef:
        pass

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        return self.dsl_function_registry.supports_function(dsl_function_def)

    def import_vector(self, vector: T, index: int = 0) -> VectorRef:
        return self.implementations[index].import_vector(vector)

    def export_vector(self, vector_ref: VectorRef) -> T:
        return self.implementations[index].export_vector(vector_ref)

    def delete_vector(self, vector_ref: VectorRef) -> None:
        self._delete_vector(vector_ref.id)

    def _delete_vector(self, vector_ref_id: Hashable) -> None:
        """Actually deletes vector internally on all implementations

        Args:
            vector_ref_id: The id of the VectorRef which should be deleted
        """

        if vector_ref_id in self._vector_ref_lookup:
            internal_vector_ref = self._vector_ref_lookup.pop(vector_ref_id)
            for implementation in self.implementations:
                implementation.delete_vector(internal_vector_ref)

    def start_profiling(
        self,
        *profilers: List[Hashable],
        implementations: Optional[List[VSAImplementation]] = None,
    ) -> None:
        """Starts profiling

        Starts profiling of specified profilers.
        Profiling continues until :func:`~brainlib.vsa.VSA.end_profiling`
        has been called

        Args:
            profilers: The id of the profilers to profile
            implementations: List of implementations to start profiling. If not provided, profiling is
                started on all supported implementations

        Raises:
            UnknownVSAImplementationError: If a implementation is provided, which is not registered
            ProfilerNotSupportedError: If implementations are specified, and at least one of the specified
                implementations does not support any of the specified profilers
        """

        if implementations is not None:
            for implementation in implementations:
                if implementation.vsa is not self:
                    raise UnknownVSAImplementationError(f"{implementation} is unknown")
                for profiler in profilers:
                    if profiler not in implementation.supported_profilers:
                        raise ProfilerNotSupportedError(
                            f"{implementation} does not support {profiler}"
                        )
            for implementation in implementations:
                implementation.start_profiling(*profilers)
        else:
            for implementation in self.implementations:
                implementation.start_profiling(
                    list(set(profilers) & set(implementation.supported_profilers))
                )

    def end_profiling(
        self, implementations: Optional[List[VSAImplementation]] = None
    ) -> Dict[VSAImplementation, Dict[Hashable, Any]]:
        """Ends all profiling

        Ends all profiling and returns the collected results

        Args:
            implementations: List of implementations to end profiling. If not provided, profiling is
                ended on all supported implementations

        Returns:
            The results of all profilers that were previously
            started by profiler

        Raises:
            UnknownVSAImplementationError: If a implementation is provided, which is not registered
        """

        if implementations is not None:
            for implementation in implementations:
                if implementation.vsa is not self:
                    raise UnknownVSAImplementationError(f"{implementation} is unknown")
        else:
            implementations = self.implementations
        return {
            implementation: implementation.end_profiling()
            for implementation in implementations
        }

    def create_plugin(
        self,
        config: VSAPluginConfig,
        data: Optional[VSAPluginData] = None,
    ) -> VSAPlugin:
        """Create a VSAPlugin
        Creates a VSAPlugin based on the provided config.
        If data is provided, the newly created plugin is initalized, too.
        By default the first available implementation is used to provide the plugin.
        Args:
            config: The config which defines the plugin
            data: If provided used to initialize the created plugin
        Returns:
            The created VSAPlugin
        Raises:
            Exception: If no implementation for the plugin is available
        """

        for implementation in self.implementations:
            if implementation.supports_plugin(config):
                plugin = implementation.create_plugin(config)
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
            raise ConfigConflictError(
                "The config associated with the provided state does not match "
                + "the config of this VSA. Please Provide a VSAData with the correct config."
            )
        if len(self.plugins) > 0:
            raise HasPluginsError(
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


class ConfigConflictError(Exception):
    """Thrown to indicate that the config of the provided state does not match the config of the VSA"""


class HasPluginsError(Exception):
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


class VSAImplementationHasVSAError(Exception):
    """Thrown when a provided VSAImplementation already has a registered VSA"""


class ProfilerNotSupportedError(Exception):
    """Thrown if a VSAImplementation does not support a profiler"""


class UnknownVSAImplementationError(Exception):
    """Thrown if a VSAImplementation is unknown"""
