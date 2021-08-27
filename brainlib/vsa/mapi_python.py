import numpy
import numpy.typing
from typing import List, Tuple, Optional, Dict, Any, Callable, Type, TypeVar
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
        return [self.dsl_function_compose_tuple, self.dsl_function_compose_array]

    @property
    def _implementations(self) -> Dict[Type[DSLFunctionDef], Callable]:
        """Maps a DSLFunctionDef type to an internal implementation.

        Returns:
            A dict that maps a DSLFunctionDef type to an internal implementation.
        """
        return {
            ComposeTuple: self.dsl_function_compose_tuple,
            ComposeArray: self.dsl_function_compose_array,
            Const: self.dsl_function_const,
            PythonFunction: self.dsl_function_python_function,
            Ident: self.dsl_function_ident,
            Perm: self.dsl_function_perm,
            Foreach: self.dsl_function_foreach,
            If: self.dsl_function_if,
            Seq: self.dsl_function_seq,
            Xor: self.dsl_function_xor,
            Not: self.dsl_function_not,
            LesserThan: self.dsl_function_lesser_than,
            LesserEquals: self.dsl_function_lesser_equals,
            GreaterThan: self.dsl_function_greater_than,
            GreaterEquals: self.dsl_function_greater_equals,
            Equals: self.dsl_function_equals,
            NotEquals: self.dsl_function_not_equals,
            Min: self.dsl_function_min,
            Max: self.dsl_function_max,
            And: self.dsl_function_and,
            Or: self.dsl_function_or,
            Add: self.dsl_function_add,
            Sub: self.dsl_function_sub,
            Mul: self.dsl_function_mul,
            TrueDiv: self.dsl_function_true_div,
            FloorDiv: self.dsl_function_floor_div,
            Sqrt: self.dsl_function_sqrt,
            Sin: self.dsl_function_sin,
            Cos: self.dsl_function_cos,
            Floor: self.dsl_function_floor,
            Ceil: self.dsl_function_ceil,
            Round: self.dsl_function_round,
            Bundle: self.dsl_function_bundle,
            Bind: self.dsl_function_bind,
            Permutate: self.dsl_function_permutate,
        }

    @property
    def supported_atomic_dsl_function_def_types(self):
        """Builds list of supported atomic DSLFunctionDef types from .`self.mplementations` dictionary."""
        return self._implementations.keys()

    @property
    @abstractmethod
    def _dsl_types(self) -> Dict[DSLType, Callable]:
        """Maps DSLType to an internally used type."""

    def compile(
        self, dsl_function_def: DSLFunctionDef, supports_recursion: bool = True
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

        input_type = self._match_type(
            dsl_function_def.traverse_to_inner().active_io_configuration[0]
        )
        output_type = self._match_type(dsl_function_def.active_io_configuration[1])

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

    def export_vector(self, ref: InternalVectorRef) -> numpy.typing.NDArray[numpy.intc]:
        raise NotImplementedError()

    def import_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> InternalVectorRef:
        raise NotImplementedError()

    def import_unnormalized_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> InternalVectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: InternalVectorRef) -> None:
        raise NotImplementedError()

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()

    @abstractmethod
    def dsl_function_compose_tuple(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_compose_array(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_const(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_python_function(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_ident(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_perm(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_foreach(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_if(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_seq(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_xor(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_not(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_lesser_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_lesser_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_greater_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_greater_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_not_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_min(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_max(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_and(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_or(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_add(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_sub(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_mul(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_true_div(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_floor_div(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_sqrt(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_sin(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_cos(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_floor(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_ceil(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_round(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_bind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    @abstractmethod
    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass
