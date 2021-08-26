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
