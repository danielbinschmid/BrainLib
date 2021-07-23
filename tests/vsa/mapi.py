import numpy
import numpy.typing
from typing import List, Tuple, NoReturn, Optional, Dict, Any
from collections.abc import Hashable
from brainlib.vsa import (
    VSA,
    VSAImplementation,
    VSAPluginDef,
    VSAPluginConfig,
    VSAPlugin,
    VectorRef,
    VSAConfig,
    VSAPluginRegistry,
    VSAImplementationDef,
)
from brainlib.dsl import DSLFunctionDef, DSLFunction, DSLType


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


class MAPINumpy(VSAImplementation[numpy.typing.NDArray[numpy.intc]]):
    """A demo implementation for MAPI using NumPy.
    Note:
        Only for test usage.
    """

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        self._check_postponed_method_consistency(dsl_function_def)

        def recurse(
            dsl_function_def: DSLFunctionDef, dsl_function=lambda x: x
        ) -> DSLFunction:
            if dsl_function_def.key != None:
                dsl_function_tmp = dsl_function
                key = dsl_function_def.key
                dsl_function = lambda x: dsl_function_tmp(x)[key]
                return recursion_footer(dsl_function_def, dsl_function)
            implementation = {
                "Bundle": lambda x: sum(x),
                "Bind": lambda x: numpy.multiply(*x),
                "Permutate": lambda x: numpy.roll(x, 1),
                "Ident": lambda x: x,
                "ComposeArray": lambda x: [
                    x,
                ],
                "ComposeTuple": lambda x: (x,),
            }
            next_step = implementation[type(dsl_function_def).__name__]
            dsl_function_tmp = dsl_function
            dsl_function = lambda x: dsl_function_tmp(next_step(x))
            return recursion_footer(dsl_function_def, dsl_function)

        def recursion_footer(dsl_function_def, dsl_function):
            if dsl_function_def.input_argument != None:
                return recurse(dsl_function_def.input_argument, dsl_function)
            else:
                return dsl_function

        dsl_function_tmp = recurse(dsl_function_def)
        input_type = self._match_type(
            dsl_function_def.traverse_to_inner()[0].active_io_configuration[0]
        )
        output_type = self._match_type(dsl_function_def.active_io_configuration[1])

        def dsl_function(input_argument: input_type) -> output_type:
            return dsl_function_tmp(input_argument)

        return dsl_function

    def _check_postponed_method_consistency(self, dsl_function_def):
        if dsl_function_def.postponed_methods:
            raise Exception(
                "At least one postponed method was not continued during DSLFunctionDef construction."
            )
        while dsl_function_def.input_argument != None:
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

    def supports_function(self, function_def: DSLFunctionDef) -> bool:
        return type(function_def).__name__ in [
            "Bundle",
            "Bind",
            "Permutate",
            "Ident",
            "ComposeArray",
            "ComposeTuple",
        ]

    def supports_plugin(self, plugin_def: VSAPluginDef) -> bool:
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        raise NotImplementedError()

    def export_vector(self, ref: VectorRef) -> numpy.typing.NDArray[numpy.intc]:
        raise NotImplementedError()

    def import_vector(self, vector: numpy.typing.NDArray[numpy.intc]) -> VectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: VectorRef) -> NoReturn:
        raise NotImplementedError()

    def start_profiling(*profilers: List[Hashable]) -> NoReturn:
        raise NotImplementedError()

    def end_profiling() -> Dict[Hashable, Any]:
        raise NotImplementedError()


class MAPINumpyDef(VSAImplementationDef):
    """Definition for MAPINumpy"""

    def __init__(self):
        self.implementation_id = "MAPINumpy"
        self.vsa_id = "MAPI"

    def is_hardware_supported(self):
        return True

    def supports_config(self, vsa_config: VSAConfig) -> bool:
        return True

    def calc_efficiency(self, vsa_config: VSAConfig) -> float:
        return 1

    def create_implementation(self, vsa_config: VSAConfig) -> VSAImplementation:
        return MAPINumpy(vsa_config)
