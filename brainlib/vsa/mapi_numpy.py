import numpy
import numpy.typing
from math import sqrt, sin, cos, floor, ceil
from typing import Iterable, Any, List
from .vsa import VSA, VSAConfig
from .vsa_implementation import VSAImplementationDef, VSAImplementation
from .vsa_plugin import VSAPlugin, VSAPluginDef, VSAPluginConfig
from .mapi_python import MAPIConfig, MAPIPython
from ..dsl import DSLFunctionDef, DSLFunction
from ..dsl.dsl_types import *


class MAPI(VSA[numpy.typing.NDArray[numpy.intc]]):
    """VSA using Multiply add permutate with intergers

    Bind is defined using elementwise multiplication.
    Bundle is defined by elementwise addition.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, implementations: List[VSAImplementation]):
        super().__init__(implementations, MAPIConfig())


class MAPINumpy(MAPIPython[numpy.typing.NDArray[numpy.intc]]):
    """The documentation for all functions `dsl_function_` following the DSLFunctionDef refomatted in Python convention.

    TODO: Put independent implementations in superclass.
    """

    @property
    def _dsl_types(self):
        dsl_types = {
            BoolType: lambda: numpy.bool_.__name__,
            IntType: lambda: numpy.intc.__name__,
            FloatType: lambda: numpy.single.__name__,
            VectorType: lambda: numpy.ndarray.__name__,
            UVectorType: lambda: numpy.ndarray.__name__,
        }
        if super()._dsl_types is not None:
            return super()._dsl_types.update(dsl_types)
        return dsl_types

    def supports_plugin(self, plugin_def: VSAPluginDef) -> bool:
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        raise NotImplementedError()

    def dsl_function_compose_tuple(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if len(dsl_function_def.inner_dsl_function_defs) == 0:
            compiled_dsl_functions = [lambda x: x]
        else:
            compiled_dsl_functions = [
                self.compile(input_argument)
                for input_argument in dsl_function_def.inner_dsl_function_defs
            ]

        def dsl_function_tmp(input_argument: Any) -> Any:
            return dsl_function(
                (
                    *[
                        inner_dsl_function(input_argument)
                        for inner_dsl_function in compiled_dsl_functions
                    ],
                )
            )

        return dsl_function_tmp

    def dsl_function_compose_array(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if len(dsl_function_def.inner_dsl_function_defs) == 0:
            compiled_dsl_functions = [lambda x: x]
        else:
            compiled_dsl_functions = [
                self.compile(input_argument)
                for input_argument in dsl_function_def.inner_dsl_function_defs
            ]

        def dsl_function_tmp(input_argument: Any) -> Any:
            return dsl_function(
                [
                    inner_dsl_function(input_argument)
                    for inner_dsl_function in compiled_dsl_functions
                ]
            )

        return dsl_function_tmp

    def dsl_function_const(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(dsl_function_def.value)

    def dsl_function_python_function(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(dsl_function_def.python_function(x))

    def dsl_function_ident(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x)

    def dsl_function_perm(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if len(dsl_function_def.permutation) == 0:
            return lambda x: None
        elif len(dsl_function_def.permutation) == 1:
            return lambda x: dsl_function(x[dsl_function_def.permutation[0]])
        else:
            l = lambda x: dsl_function(
                (*[x[key] for key in dsl_function_def.permutation],)
            )
            return l

    def dsl_function_foreach(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        compiled_dsl_function = self.compile(
            dsl_function_def.inner_dsl_function_defs[0]
        )

        def dsl_function_tmp(input_argument: Iterable) -> Any:
            results = []
            for element in input_argument:
                result = compiled_dsl_function(element)
                if result is not None:
                    results.append(result)
            if len(results) == 0:
                return None
            return dsl_function(results)

        return dsl_function_tmp

    def dsl_function_if(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            if input_argument[0]:
                return dsl_function(input_argument[1])
            else:
                return dsl_function(input_argument[2])

        return dsl_function_tmp

    def dsl_function_seq(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if len(dsl_function_def.inner_dsl_function_defs) == 0:
            compiled_dsl_functions = [lambda x: x]
        else:
            compiled_dsl_functions = [
                self.compile(input_argument)
                for input_argument in dsl_function_def.inner_dsl_function_defs
            ]

        def dsl_function_tmp(input_argument: Any) -> Any:
            for dsl_function_element in compiled_dsl_functions[:-1]:
                dsl_function_element(input_argument)
            return compiled_dsl_functions[-1](input_argument)

        return dsl_function_tmp

    def dsl_function_xor(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] ^ x[1])

    def dsl_function_not(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(not x)

    def dsl_function_lesser_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] < x[1])

    def dsl_function_lesser_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] <= x[1])

    def dsl_function_greater_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] > x[1])

    def dsl_function_greater_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] >= x[1])

    def dsl_function_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] == x[1])

    def dsl_function_not_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] != x[1])

    def dsl_function_min(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(min(x))

    def dsl_function_max(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(max(x))

    def dsl_function_and(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(all(x))

    def dsl_function_or(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(any(x))

    def dsl_function_add(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sum(x))

    def dsl_function_sub(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] - sum(x[1:]))

    def dsl_function_mul(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] * x[1])

    def dsl_function_true_div(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] / x[1])

    def dsl_function_floor_div(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(floor(x[0] / x[1]))

    def dsl_function_sqrt(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sqrt(x))

    def dsl_function_sin(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sin(x))

    def dsl_function_cos(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(cos(x))

    def dsl_function_floor(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(floor(x))

    def dsl_function_ceil(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(ceil(x))

    def dsl_function_round(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(round(x))

    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sum(x))

    def dsl_function_bind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(numpy.multiply(*x))

    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(numpy.roll(x, 1))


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
