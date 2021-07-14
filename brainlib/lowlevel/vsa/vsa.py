from typing import TypeVar, NoReturn
from .vsa_base import VSABase
from .vsa_implementation import VSAImplementation
from .vector_ref import VectorRef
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

    def __init__(self, implementation: VSAImplementation, config, data=None):
        """Create new VSA with defined implementation

        Creates a new VSA with a defined implementation, config and data

        Args:
            implementation: The VSAImplementation used to perform Hyperdimensional Computing
            config: Defines vector length and other HDC properties
            data: Serialized data of a VSA, including vectors and HDC stores
        """

        self.implementation = implementation
        self.config = config
        self.data = data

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
