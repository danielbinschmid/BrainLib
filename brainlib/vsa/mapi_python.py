import numpy
from typing import (
    List,
    Tuple,
    Optional,
    Dict,
    Any,
    Callable,
    Type,
    TypeVar,
    Iterable,
    Union,
)
from collections.abc import Hashable
from abc import abstractmethod, ABC
from .vsa import VSAConfig
from .vsa_python import VSAPythonImplementation
from .vector_ref import InternalVectorRef
from ..dsl import *
from ..dsl.dsl_function import DoubleBranchingError


class MAPIConfig(VSAConfig):
    """Simple config for MAPI

    Sets vector length to 10000 by default
    """

    def __init__(
        self,
        vector_length: int = 10000,
    ):
        super().__init__("MAPI", vector_length)


TVector = TypeVar("TVector")
TUnnormalizedVector = TypeVar("TUnnormalizedVector")


class MAPIPython(VSAPythonImplementation[TVector, TUnnormalizedVector], ABC):
    """MAPI implementation using Python and Numpy features."""

    @property
    def _recursive_implementations(self) -> List[Callable]:
        """Defines DSLFunction implementations invoke a recursive compile call.

        Returns:
            A list of all recursive implementations.
        """
        return []

    @property
    def _implementations(self) -> Dict[Type[DSLFunctionDef], Callable]:
        """Maps a DSLFunctionDef type to an internal implementation.

        Returns:
            A dict that maps a DSLFunctionDef type to an internal implementation.
        """
        return {
            Bind: self.dsl_function_bind,
            Bundle: self.dsl_function_bundle,
            Permutate: self.dsl_function_permutate,
        }

    @property
    @abstractmethod
    def _dsl_types(self) -> Dict[DSLType, Callable]:
        """Maps DSLType to an internally used type."""

    def compile(
        self, dsl_function_def: DSLFunctionDef, supports_recursion: bool = False
    ) -> DSLFunction:
        """
        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function
            supports_recursion: If the specific call should support a recursive call of `compile`.

        Raises:
            DoubleBranchingError
        """
        self._check_postponed_method_consistency(dsl_function_def)

        dsl_function = lambda x: x
        while True:
            implementation = self._implementations[type(dsl_function_def)]
            if (
                implementation in self._recursive_implementations
                and supports_recursion is False
            ):
                raise DoubleBranchingError()
            dsl_function = implementation(dsl_function, dsl_function_def)
            if dsl_function_def.input_argument is not None:
                dsl_function_def = dsl_function_def.input_argument
            else:
                break

        inner_active_io_configuration = (
            dsl_function_def.traverse_to_inner().active_io_configuration
        )
        assert inner_active_io_configuration is not None
        (inner_input_type, _) = inner_active_io_configuration
        outer_active_io_configuration = dsl_function_def.active_io_configuration
        assert outer_active_io_configuration is not None
        (_, outer_output_type) = outer_active_io_configuration

        input_type = self._match_type(inner_input_type)
        output_type = self._match_type(outer_output_type)

        dsl_function_tmp = dsl_function

        def dsl_function(input_argument: Optional[input_type] = None) -> output_type:
            """Wraps compiled exisiting function for type checking compatibility."""
            return dsl_function_tmp(input_argument)

        return dsl_function

    def _check_postponed_method_consistency(self, dsl_function_def):
        if dsl_function_def.postponed_methods:
            raise Exception(
                "At least one postponed method was not continued during DSLFunctionDef construction.",
                dsl_function_def,
                dsl_function_def.postponed_methods,
            )
        while dsl_function_def.input_argument is not None:
            dsl_function_def = dsl_function_def.input_argument

    def _match_type(self, dsl_type: DSLType):
        """Matches DSLType to internal Python or Numpy datatype.

        Args:
            dsl_type: The type to convert.
        """

        def compose_tuple() -> Type[Tuple[Any]]:
            """Recursively used to compose tuple with Python and Numpy datatypes."""
            assert isinstance(dsl_type, TupleType)
            tuple_types = [
                self._match_type(tuple_subtype) for tuple_subtype in dsl_type.dsl_types
            ]
            identity = lambda *x: x
            return Tuple[identity(*tuple_types)]

        dsl_types = {
            ArrayType: lambda: List[self._match_type(dsl_type.dsl_type)],
            TupleType: compose_tuple,
            DSLType: lambda: Any,
            VoidType: lambda: None,
        }
        if self._dsl_types is not None:
            dsl_types.update(self._dsl_types)
        type_function = dsl_types[type(dsl_type)]
        return type_function()

    def export_vector(
        self, ref: InternalVectorRef
    ) -> Union[TVector, TUnnormalizedVector]:
        raise NotImplementedError()

    def import_vector(self, vector: TVector) -> InternalVectorRef:
        raise NotImplementedError()

    def import_unnormalized_vector(
        self, vector: TUnnormalizedVector
    ) -> InternalVectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: InternalVectorRef) -> None:
        raise NotImplementedError()

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()

    @abstractmethod
    def dsl_function_bind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_unbind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_unbundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_unpermutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_random_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_set_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_copy(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass
