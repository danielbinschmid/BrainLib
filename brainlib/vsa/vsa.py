from __future__ import annotations

import itertools

from .vector_ref import VectorRef, InternalVectorRef
from typing import TypeVar, List, Optional, Dict, Any, Union, Tuple, Generic, Set
from dataclasses import dataclass
from collections.abc import Hashable
from .vsa_base import VSABase
from .vsa_implementation import VSAImplementation
from .vsa_plugin import VSAPluginConfig, VSAPlugin, VSAPluginData
from .dsl_function_registry import DSLFunctionRegistry, DSLCoreFunctionRegistry
import brainlib.dsl as dsl


TVector = TypeVar("TVector")
TUnnormalizedVector = TypeVar("TUnnormalizedVector")


class VSA(VSABase[TVector, TUnnormalizedVector, VectorRef]):
    """Implementation of a Vector Symbolic Architecture
    A VSA is an implementation of a Vector Symbolic Architecture an can be used to
    perform Hyperdimensional Computing (HDC). The type of vector used by the specific VSA
    is defined by the generic type ``T``, methods to import and export vectors are
    provided.
    If a vector is imported, a VectorRef is returned, the vector is internally saved
    until the vector is deleted using :func:`~brainlib.vsa.VSABase.delete_vector`.
    HDC methods are executed by first compiling a DSLFunction using
    :func:`~brainlib.vsa.VSABase.compile`, and then calling the returned function.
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
    vector_refs: Dict[Hashable, Tuple[VectorRef, InternalVectorRef]]
    """All VectorRefs-InternalVectorRef pairs which are known to the outside by id
    May not contain all InternalVectorRefs"""

    def __init__(
        self,
        implementations: List[VSAImplementation],
        config: VSAConfig,
        dsl_core_function_registry: DSLCoreFunctionRegistry = None,
        data: Optional[VSAData[TVector, TUnnormalizedVector]] = None,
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
        self.vector_refs = {}

        if data is not None:
            self.setstate(data)

    @property
    def supported_profilers(self, index: int = 0) -> List[Hashable]:
        return self.implementations[index].supported_profilers

    def compile(self, dsl_function_def: dsl.DSLFunctionDef) -> dsl.DSLFunction:
        return self.dsl_function_registry.compile(dsl_function_def)

    def _dsl_function_wrapper(self, dsl_function: dsl.DSLFunction) -> dsl.DSLFunction:
        """Replaces input VectorRefs with their internal counterpart
        and replaces output InternalVectorRefs with their non-internal counterpart

        Args:
            dsl_function: The function which is escaped

        Returns:
            A new created function including the escapes
        """

        return lambda input_: self._escape_internal(
            dsl_function(self._escape_external(input_))
        )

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

    def _escape_internal_tuple(
        self, internal_tuple: Tuple[Any, ...]
    ) -> Tuple[Any, ...]:
        """Escapes an internal tuple

        Args:
            internal_tuple: The tuple to escape

        Returns:
            The escaped tuple, has the same structure, except for replaced InternalVectorRefs
        """

        return tuple(
            self._escape_internal(tuple_element) for tuple_element in internal_tuple
        )

    def _escape_internal_vector(self, internal_vector: InternalVectorRef) -> VectorRef:
        """Escapes an InternalVectorRef

        Args:
            internal_vector: The InternalVectorRef to escape

        Returns:
            A VectorRef representing the InternalVectorRef
        """

        vector_ref, _ = self.vector_refs.get(internal_vector.id)
        if vector_ref is None:
            vector_ref = VectorRef(internal_vector.id, internal_vector.unnormalized)
            self.vector_refs[internal_vector.id] = (vector_ref, internal_vector)
        return vector_ref

    def _escape_external(self, external: Any) -> Any:
        """Escapes an external object

        Args:
            external: The object to escape

        Returns:
            The escaped object, has the same structure, except for replaced VectorRefs
        """

        if isinstance(external, list):
            return self._escape_external_list(external)
        elif isinstance(external, tuple):
            return self._escape_external_tuple(external)
        elif isinstance(external, VectorRef):
            return self._escape_external_vector(external)
        else:
            return external

    def _escape_external_list(self, external_list: List[Any]) -> List[Any]:
        """Escapes an external list

        Args:
            external_list: The list to escape

        Returns:
            The escaped list, has the same structure, except for replaced VectorRefs
        """

        return [self._escape_external(list_element) for list_element in external_list]

    def _escape_external_tuple(
        self, external_tuple: Tuple[Any, ...]
    ) -> Tuple[Any, ...]:
        """Escapes an external tuple

        Args:
            external_tuple: The tuple to escape

        Returns:
            The escaped tuple, has the same structure, except for replaced VectorRefs
        """

        return tuple(
            self._escape_external(tuple_element) for tuple_element in external_tuple
        )

    def _escape_external_vector(self, external_vector: VectorRef) -> VectorRef:
        """Escapes an VectorRef

        Args:
            external_vector: The VectorRef to escape

        Returns:
            A VectorRef representing the VectorRef
        """

        _, internal_vector_ref = self.vector_refs.get(external_vector.id)
        if internal_vector_ref is None:
            raise UnknownVectorRefError(f"{external_vector} is unknown")
        return internal_vector_ref

    def supports_function(self, dsl_function_def: dsl.DSLFunctionDef) -> bool:
        return self.dsl_function_registry.supports_function(dsl_function_def)

    def import_vector(
        self, vector: TVector, implementation: Optional[VSAImplementation] = None
    ) -> VectorRef:
        """Imports a vector

        Imports a vector and saves it in an internal representation.
        The returned VectorRef is valid until it is deleted using
        delete_vector

        Args:
            vector: The vector to import
            implementation: If provided, the vector is imported into this VSAImplementation
                Defaults to the first implementation

        Note:
            VSAImplementations, which the vector is not imported in still have access
            to the vector

        Returns:
            A reference to the imported vector
        """

        implementation = implementation or self.implementations[0]
        vector_ref = implementation.import_vector(vector)
        return self._escape_internal_vector(vector_ref)

    def import_unnormalized_vector(
        self,
        vector: TUnnormalizedVector,
        implementation: Optional[VSAImplementation] = None,
    ) -> VectorRef:
        """Imports an unnormalized vector

        Imports an unnormalized vector and saves it in an internal representation.
        The returned VectorRef is valid until it is deleted using
        delete_vector

        Args:
            vector: The vector to import
            implementation: If provided, the vector is imported into this VSAImplementation
                Defaults to the first implementation

        Note:
            VSAImplementations, which the vector is not imported in still have access
            to the vector

        Returns:
            A reference to the imported vector
        """

        implementation = implementation or self.implementations[0]
        vector_ref = implementation.import_unnormalized_vector(vector)
        return self._escape_internal_vector(vector_ref)

    def export_vector(
        self, vector_ref: VectorRef
    ) -> Union[TVector, TUnnormalizedVector]:
        vector_ref, _ = self.vector_refs.get(vector_ref.id)
        if vector_ref is None:
            raise UnknownVectorRefError()
        else:
            return vector_ref.owning_implementation.export_vector(vector_ref)

    def delete_vector(self, vector_ref: VectorRef) -> None:
        vector_ref, _ = self.vector_refs.pop(vector_ref.id, None)
        if vector_ref is None:
            raise UnknownVectorRefError()
        elif vector_ref.reference_counter == 0:
            for implementation in self.implementations:
                implementation.delete_vector(vector_ref)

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
    ) -> VSAPlugin:
        """Create a VSAPlugin
        Creates a VSAPlugin based on the provided config.
        If data is provided, the newly created plugin is initalized, too.
        By default the first available implementation is used to provide the plugin.
        Args:
            config: The config which defines the plugin
        Returns:
            The created VSAPlugin
        Raises:
            PluginNotSupportedError: If no implementation for the plugin is available
        """

        for implementation in self.implementations:
            if implementation.supports_plugin(config):
                plugin = implementation.create_plugin(config)
                self.plugins.append(plugin)
                return plugin
        raise PluginNotSupportedError(f"Plugin {config} is not supported")

    def setstate(self, state: VSAData[TVector, TUnnormalizedVector]) -> None:
        """Initializes the VSA from a predefined VSAData
        Also imports the plugins
        Args:
            state: The serializable internal state of the VSA
        Raises:
            ConfigConflictError: If this VSA has a different config than the provided state
            HasPluginsError: If this VSA already has plugins
        """
        if state.config != self.config:
            raise ConfigConflictError(
                f"The config associated with the provided state {state.config} does not match "
                + f"the config of this VSA {self.config}. Please Provide a VSAData with the correct config."
            )
        if len(self.plugins) > 0:
            raise HasPluginsError(
                "Optional data argument cannot be applied due to already existent plugins."
            )

        default_implementation = self.implementations[0]
        deserialized_vector_refs: Dict[Hashable, InternalVectorRef] = {
            **{
                id_: default_implementation.import_vector(vector)
                for id_, vector in state.vector_datas.items()
            },
            **{
                id_: default_implementation.import_unnormalized_vector(vector)
                for id_, vector in state.unnormalized_vector_datas.items()
            },
        }
        for vector_id in state.vector_refs:
            internal_vector_ref = deserialized_vector_refs[vector_id]
            self.vector_refs[vector_id] = (
                VectorRef(internal_vector_ref.id, internal_vector_ref.unnormalized),
                internal_vector_ref,
            )
        for plugin_data in state.plugins:
            plugin = self.create_plugin(plugin_data.config)
            plugin.setstate(plugin_data, deserialized_vector_refs)

    def getstate(self) -> VSAData[TVector, TUnnormalizedVector]:
        """Gets the state of the VSA
        Returns:
            A VSAData which also includes the state of all plugins
        """
        vector_refs: Set[InternalVectorRef] = set(
            itertools.chain(*[plugin.get_vectors() for plugin in self.plugins])
        )
        return VSAData(
            config=self.config,
            plugins=[plugin.getstate() for plugin in self.plugins],
            vector_refs=list(self.vector_refs.keys()),
            vector_datas={
                vector.id: vector.owning_implementation.export_vector(vector)
                for vector in vector_refs
                if not vector.unnormalized
            },
            unnormalized_vector_datas={
                vector.id: vector.owning_implementation.export_vector(vector)
                for vector in vector_refs
                if vector.unnormalized
            },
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
class VSAData(Generic[TVector, TUnnormalizedVector]):
    """Serializable data of a VSA
    Contains the used config, and all vectors and stores.
    Can be used to create a new VSA
    """

    config: VSAConfig
    """Associated config which defines the VSA, vector length and other properties"""
    plugins: List[VSAPluginData]
    """Data for plugins of the VSA"""
    vector_refs: List[Hashable]
    """VectorRefs which are known to the outside, and therefore have to be kept even if present
    in no plugin"""
    vector_datas: Dict[Hashable, TVector]
    """Data of normalized vectors"""
    unnormalized_vector_datas: Dict[Hashable, TUnnormalizedVector]
    """Data of unnormalized vectors"""


class VSAImplementationHasVSAError(Exception):
    """Thrown when a provided VSAImplementation already has a registered VSA"""


class ProfilerNotSupportedError(Exception):
    """Thrown if a VSAImplementation does not support a profiler"""


class UnknownVSAImplementationError(Exception):
    """Thrown if a VSAImplementation is unknown"""


class UnknownVectorRefError(Exception):
    """Thrown if a VectorRef is internally unknown and was probably deleted"""


class PluginNotSupportedError(Exception):
    """Thrown if a plugin is not supported by any implementation"""
