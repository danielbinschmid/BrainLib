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
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            vectors = numpy.multiply(*vectors)
            for vector, internal_vector in zip(vectors, input_argument):
                self.set_current_vector(internal_vector, vector)
            return dsl_function(vectors)

        return dsl_function_tmp

    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            vectors = sum(vectors)
            for vector, internal_vector in zip(vectors, input_argument):
                self.set_current_vector(internal_vector, vector)
            return dsl_function(vectors)

        return dsl_function_tmp

    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, 1)
            self.set_current_vector(input_argument, vector)
            return dsl_function(vector)

        return dsl_function_tmp

    def dsl_function_unbind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            for vector in vectors[1:]:
                vectors[0] / vector
                vectors[0] = vectors[0].astype(numpy.intc)
                assert isinstance(dsl_function_def, Unbind)
                if dsl_function_def.output_type == VectorType():
                    vectors[0] = self.dsl_function_normalize(lambda x: x, vectors[0])
            self.set_current_vector(input_argument[0], vectors[0])
            return dsl_function(vectors[0])

        return dsl_function_tmp

    def dsl_function_unbundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            for vector in vectors[1:]:
                vectors[0] - vector
                assert isinstance(dsl_function_def, Unbundle)
                if dsl_function_def.output_type == VectorType():
                    vectors[0] = self.dsl_function_normalize(lambda x: x, vectors[0])
            self.set_current_vector(input_argument[0], vectors[0])
            return dsl_function(vectors[0])

        return dsl_function_tmp

    def dsl_function_unpermutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Iterable) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, -1)
            self.set_current_vector(input_argument, vector)
            return dsl_function(vector)

        return dsl_function_tmp

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            norm = numpy.linalg.norm(vector)
            vector = input_argument * (self.config.vector_length / norm)
            self.set_current_vector(input_argument, vector)
            return dsl_function(vector)

        return dsl_function_tmp

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        """Calculates the cosine similarity."""

        def dsl_function_tmp(input_argument: Any) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            inner_product = numpy.inner(vectors[0], vectors[1])
            norm_product = numpy.linalg.norm(vectors[0], vectors[1])
            similarity = inner_product / norm_product
            return similarity

        return dsl_function_tmp

    def dsl_function_random_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = numpy.random.rand(1, self.config.vector_length)
            self.set_current_vector(
                self.self.implementations[0].next_vector_ref, vector
            )
            return dsl_function_def(vector)

        return dsl_function_tmp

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
