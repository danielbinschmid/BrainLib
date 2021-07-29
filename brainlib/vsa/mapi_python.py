import numpy
import numpy.typing
from typing import List, Tuple, Optional, Dict, Any
from collections.abc import Hashable
from abc import abstractmethod
from .vsa import VSA, VSAConfig
from .vsa_implementation import VSAImplementationDef
from .vsa_python import VSAPythonImplementation
from .vsa_plugin import VSAPluginDef, VSAPluginConfig, VSAPlugin
from .vector_ref import VectorRef
from .vsa_plugin_registry import VSAPluginRegistry
from ..dsl import DSLFunctionDef, DSLFunction, DSLType


class MAPIConfig(VSAConfig):
    """Simple config for MAPI

    Sets vector length to 10000 by default
    """

    def __init__(
        self,
        vector_length: int = 10000,
        force_implementation: Optional[Hashable] = None,
    ):
        super().__init__("MAPI", vector_length, force_implementation)


class MAPI(VSA[numpy.typing.NDArray[numpy.intc]]):
    """VSA using Multiply add permutate with intergers

    Bind is defined using elementwise multiplication.
    Bundle is defined by elementwise addition.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, registry: VSAPluginRegistry):
        super().__init__(registry, MAPIConfig())


class MAPIPython(VSAPythonImplementation[numpy.typing.NDArray[numpy.intc]]):
    # TODO: Maybe do this with a hacky function.

    @property
    def _implementation(self):
        return {
            "ComposeTuple": self.dsl_function_compose_tuple,
            "ComposeArray": self.dsl_function_compose_array,
            "Const": self.dsl_function_const,
            "PythonFunction": self.dsl_function_python_function,
            "Ident": self.dsl_function_ident,
            "Perm": self.dsl_function_perm,
            "Foreach": self.dsl_function_foreach,
            "If": self.dsl_function_if,
            "Seq": self.dsl_function_seq,
            "Xor": self.dsl_function_xor,
            "Not": self.dsl_function_not,
            "LesserThan": self.dsl_function_lesser_than,
            "LesserEquals": self.dsl_function_lesser_equals,
            "GreaterThan": self.dsl_function_greater_than,
            "GreaterEquals": self.dsl_function_greater_equals,
            "Equals": self.dsl_function_equals,
            "NotEquals": self.dsl_function_not_equals,
            "Min": self.dsl_function_min,
            "Max": self.dsl_function_max,
            "And": self.dsl_function_and,
            "Or": self.dsl_function_or,
            "Add": self.dsl_function_add,
            "Bundle": self.dsl_function_bundle,
            "Bind": self.dsl_function_bind,
            "Permutate": self.dsl_function_permutate,
        }

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        self._check_postponed_method_consistency(dsl_function_def)

        dsl_function = lambda x: x
        while dsl_function_def.input_argument is not None:
            dsl_function_def = dsl_function_def.input_argument
            implementation = self._implementation()[type(dsl_function_def).__name__]
            next_step = implementation(dsl_function_def)
            dsl_function = next_step(dsl_function, dsl_function_def)

        input_type = self._match_type(
            dsl_function_def.traverse_to_inner()[0].active_io_configuration[0]
        )
        output_type = self._match_type(dsl_function_def.active_io_configuration[1])

        def dsl_function(input_argument: input_type) -> output_type:
            return dsl_function_def(input_argument)

        return dsl_function

    def _check_postponed_method_consistency(self, dsl_function_def):
        if dsl_function_def.postponed_methods:
            raise Exception(
                "At least one postponed method was not continued during DSLFunctionDef construction."
            )
        while dsl_function_def.input_argument is not None:
            dsl_function_def = dsl_function_def.input_argument

    def _match_type(self, dsl_type: DSLType):
        def compose_tuple():
            tuple_types = [
                self._match_type(tuple_subtype) for tuple_subtype in dsl_type.dsl_types
            ]
            identity = lambda *x: x
            return Tuple[identity(*tuple_types)]

        dsl_types = {
            "IntType": lambda: numpy.intc.__name__,
            "FloatType": lambda: numpy.single.__name__,
            "VectorType": lambda: numpy.ndarray.__name__,
            "UVectorType": lambda: numpy.ndarray.__name__,
            "ArrayType": lambda: List[self._match_type(dsl_type.dsl_type)],
            "TupleType": compose_tuple,
        }
        type_function = dsl_types[type(dsl_type).__name__]
        return type_function()

    def export_vector(self, ref: VectorRef) -> numpy.typing.NDArray[numpy.intc]:
        raise NotImplementedError()

    def import_vector(self, vector: numpy.typing.NDArray[numpy.intc]) -> VectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: VectorRef) -> None:
        raise NotImplementedError()

    def start_profiling(*profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling() -> Dict[Hashable, Any]:
        raise NotImplementedError()

    @abstractmethod
    def dsl_function_compose_tuple(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_compose_array(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_const(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_python_function(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_ident(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_perm(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        # TODO: More useful logic.
        if dsl_function_def.key is not None:
            dsl_function_tmp = dsl_function
            key = dsl_function_def.key
            dsl_function = lambda x: dsl_function_tmp(x)[key]

    @abstractmethod
    def dsl_function_foreach(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_if(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_seq(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_xor(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_not(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_lesser_than(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_lesser_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_greater_than(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_greater_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_not_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_min(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_max(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_and(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_or(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_add(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_bundle(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass

    @abstractmethod
    def dsl_function_bind(dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef):
        pass

    @abstractmethod
    def dsl_function_permutate(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ):
        pass
