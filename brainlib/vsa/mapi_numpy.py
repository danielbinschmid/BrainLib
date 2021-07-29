import numpy
import numpy.typing
from .vsa import VSA, VSAConfig
from .vsa_implementation import VSAImplementationDef, VSAImplementation
from .vsa_plugin_registry import VSAPluginRegistry
from .mapi_python import MAPIConfig, MAPIPython
from ..dsl import DSLFunctionDef, DSLFunction, DSLType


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
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function((x,))

    def dsl_function_compose_array(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(
            [
                x,
            ]
        )

    def dsl_function_const(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_python_function(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_ident(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(x)

    def dsl_function_perm(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_foreach(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_if(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_seq(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_xor(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_not(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_lesser_than(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_lesser_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_greater_than(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_greater_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_not_equals(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_min(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_max(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_and(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_or(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_add(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_bundle(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sum(x))

    def dsl_function_bind(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(numpy.multiply(*x))

    def dsl_function_permutate(
        dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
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
