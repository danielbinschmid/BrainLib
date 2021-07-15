from __future__ import annotations
from typing import TypeVar, NoReturn
from dataclasses import dataclass
from .vsa_base import VSABase
from .vsa_implementation import VSAImplementation
from .vector_ref import VectorRef
from .vsa_plugin_registry import VSAPluginRegistry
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
    All HDC functionality is implemented by the provieded VSAImplementation

    Inputs:
        T: The vector type used
    """

    _registry: VSAPluginRegistry
    """registry used to create plugins"""
    _implementation: VSAImplementation
    """implementation used to execute DSL functions"""
    config: VSAConfig
    """config of this VSA"""

    def __init__(
        self,
        registry: VSAPluginRegistry,
        config: VSAConfig,
        data: Optional[VSAData] = None,
    ):
        """Create new VSA with defined implementation

        Creates a new VSA with a defined implementation, config and data

        Args:
            implementation: The VSAImplementation used to perform Hyperdimensional Computing
            config: Defines vector length and other HDC properties
            data: Serialized data of a VSA, including vectors and HDC stores
        """

        self._registry = registry
        self.config = config
        self._implementation = registry.create_implementation(config, self)
        if data is not None:
            self.__setstate__(data)

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        return self.implementation.compile(dsl_function_def)

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        return self.implementation.supports_function(dsl_function_def)

    def import_vector(self, vector: T) -> VectorRef:
        return self.implementation.import_vector(dsl_function_def)

    def export_vector(self, ref: VectorRef) -> T:
        return self.implementation.export_vector(dsl_function_def)

    def delete_vector(self, ref: VectorRef) -> NoReturn:
        self.implementation.delete_vector(dsl_function_def)

    def __setstate__(self, state: VSAData) -> NoReturn:
        # TODO
        pass

    def __getstate__(self) -> VSAData:
        # TODO
        pass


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


class VSAData:
    """Serializable data of a VSA

    Contains the used config, and all vectors and stores.
    Can be used to create a new VSA
    """

    config: VSAConfig
    """Associated config which defines the VSA, vector length and other properties"""
