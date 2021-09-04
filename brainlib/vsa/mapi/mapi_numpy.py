import numpy
import numpy.typing
from typing import Iterable, Type
from brainlib.vsa.vsa_plugin import VSAPlugin, VSAPluginConfig
from .mapi_python import MAPIPython
from brainlib.dsl import DSLFunctionDef, DSLFunction
from brainlib.dsl.dsl_types import *


class MAPINumpy(
    MAPIPython[numpy.typing.NDArray[numpy.intc], numpy.typing.NDArray[numpy.intc]]
):
    """The documentation for all functions `dsl_function_` following the DSLFunctionDef refomatted in Python convention.

    TODO: Put independent implementations in superclass.
    """

    @property
    def supported_atomic_dsl_function_def_types(self) -> Iterable[Type[DSLFunctionDef]]:
        return self._implementations.keys()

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

    def supports_plugin(self, plugin_config: VSAPluginConfig) -> bool:
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        raise NotImplementedError()

    def dsl_function_bind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(numpy.multiply(*x))

    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(sum(x))

    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        return lambda x: dsl_function(numpy.roll(x, 1))

    def dsl_function_unbind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_unbundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_unpermutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_random_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_set_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def dsl_function_copy(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        raise NotImplementedError()

    def internal_to_external_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def internal_to_external_unnormalized_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def external_to_internal_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def external_to_internal_unnormalized_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector
