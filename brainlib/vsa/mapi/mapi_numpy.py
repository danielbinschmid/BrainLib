from typing import Dict, Hashable, Any, List

import numpy
import numpy.typing
from brainlib.vsa.vsa_plugin import VSAPlugin, VSAPluginConfig
from .mapi_python import MAPIPython
from brainlib.dsl import (
    DSLFunctionDef,
    DSLFunction,
    Bind,
    Bundle,
    Permutate,
    Unbind,
    Unbundle,
    Unpermutate,
    Normalize,
    CalcSimilarity,
    RandomVector,
    SetVector,
    Copy,
)
import brainlib.vsa as brainlib_vsa


class MAPINumpy(
    MAPIPython[numpy.typing.NDArray[numpy.intc], numpy.typing.NDArray[numpy.intc]]
):
    """The documentation for all functions `dsl_function_` following the DSLFunctionDef refomatted in Python convention.

    TODO: Put independent implementations in superclass.
    """

    def __init__(self, config: brainlib_vsa.VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        super().__init__(config)
        self.implementations.update(
            {
                Bind: self.dsl_function_bind,
                Bundle: self.dsl_function_bundle,
                Permutate: self.dsl_function_permutate,
                Unbind: self.dsl_function_unbind,
                Unbundle: self.dsl_function_unbundle,
                Unpermutate: self.dsl_function_unpermutate,
                Normalize: self.dsl_function_normalize,
                CalcSimilarity: self.dsl_function_calc_similarity,
                RandomVector: self.dsl_function_random_vector,
                SetVector: self.dsl_function_set_vector,
                Copy: self.dsl_function_copy,
            }
        )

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

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()
