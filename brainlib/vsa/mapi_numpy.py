import numpy
import numpy.typing
from typing import Any
from .vsa import VSA, VSAConfig
from .vsa_implementation import VSAImplementationDef, VSAImplementation
from .vsa_plugin_registry import VSAPluginRegistry
from .mapi_python import MAPIConfig, MAPIPython
from ..dsl import DSLFunctionDef, DSLFunction


class MAPI(VSA[numpy.typing.NDArray[numpy.intc]]):
    """VSA using Multiply add permutate with intergers

    Bind is defined using elementwise multiplication.
    Bundle is defined by elementwise addition.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, registry: VSAPluginRegistry):
        super().__init__(registry, MAPIConfig())


class MAPINumpy(MAPIPython):
    # TODO: Put independent implementations in superclass.
    def dsl_function_compose_tuple(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function((x,))

    def dsl_function_compose_array(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(
            [
                x,
            ]
        )

    def dsl_function_const(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_python_function(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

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
            return lambda x: dsl_function(
                (x[key] for key in dsl_function_def.permutation)
            )

    def dsl_function_foreach(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_if(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_seq(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_xor(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_not(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_lesser_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_lesser_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_greater_than(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_greater_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_not_equals(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_min(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_max(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_and(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_or(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_add(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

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
