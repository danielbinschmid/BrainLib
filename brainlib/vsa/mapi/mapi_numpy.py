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
    Unbind,
    Unbundle,
    Normalize,
    RandomVector,
    SetVector,
    Copy,
    PermutateInternal,
    CalcSimilarityInternal,
    UnpermutateInternal,
    UnbundleInternal,
    UnbindInternal,
    BundleInternal,
    BindInternal,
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
                BindInternal: self.dsl_function_bind,
                BundleInternal: self.dsl_function_bundle,
                PermutateInternal: self.dsl_function_permutate,
                UnbindInternal: self.dsl_function_unbind,
                UnbundleInternal: self.dsl_function_unbundle,
                UnpermutateInternal: self.dsl_function_unpermutate,
                Normalize: self.dsl_function_normalize,
                CalcSimilarityInternal: self.dsl_function_calc_similarity,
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
        def dsl_function_tmp(input_argument: Any) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            vector = numpy.multiply(*vectors)
            assert isinstance(dsl_function_def, BindInternal)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument[0], vector)
                return dsl_function(input_argument[0])

        return dsl_function_tmp

    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            vector = sum(vectors)
            assert isinstance(dsl_function_def, BundleInternal)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument[0], vector)
                return dsl_function(input_argument[0])

        return dsl_function_tmp

    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, 1)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument, vector)
                return dsl_function(input_argument)

        return dsl_function_tmp

    def dsl_function_unbind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            for vector in vectors[1:]:
                vectors[0] = vectors[0] / vector
                vectors[0] = vectors[0].astype(numpy.intc)
                assert isinstance(dsl_function_def, UnbindInternal)
                if dsl_function_def.normalize:
                    vectors[0] = self._internal_normalization(vectors[0])
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vectors[0])
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument[0], vectors[0])
                return dsl_function(input_argument[0])

        return dsl_function_tmp

    def dsl_function_unbundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            ]
            for vector in vectors[1:]:
                vectors[0] = vectors[0] - vector
                assert isinstance(dsl_function_def, UnbundleInternal)
                if dsl_function_def.normalize:
                    vectors[0] = self._internal_normalization(vectors[0])
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vectors[0])
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument[0], vectors[0])
                return dsl_function(input_argument[0])

        return dsl_function_tmp

    def dsl_function_unpermutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, -1)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function(next_vector_ref)
            else:
                self.set_current_vector(input_argument, vector)
                return dsl_function(input_argument)

        return dsl_function_tmp

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = self._internal_normalization(vector)
            self.set_current_vector(input_argument, vector)
            return dsl_function(input_argument)

        return dsl_function_tmp

    def _internal_normalization(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        """Normalization function for numpy arrays.

        Args:
            vector: The vector to normalize.

        Returns:
            A normalized numpy array.
        """
        norm = numpy.linalg.norm([vector])
        vector = vector * (self.config.normalization_length / norm)
        vector = vector.astype(numpy.intc)
        return vector

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        """Calculates the cosine similarity."""

        def dsl_function_tmp(input_argument: Any) -> Any:
            (vector_1, vector_2) = (
                self.get_current_vector(vector_ref) for vector_ref in input_argument
            )
            inner_product = numpy.inner(vector_1, vector_2)
            norm_1 = numpy.linalg.norm([vector_1])
            norm_2 = numpy.linalg.norm([vector_2])
            norm_product = norm_1 * norm_2
            similarity = inner_product / norm_product
            return similarity

        return dsl_function_tmp

    def dsl_function_random_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            (minimum_value, maximum_value) = self.config.random_value_range
            vector = numpy.random.randint(
                minimum_value, maximum_value, size=self.config.vector_length
            )
            next_vector_ref = self.next_vector_ref(True)
            self.set_current_vector(next_vector_ref, vector)
            return dsl_function(next_vector_ref)

        return dsl_function_tmp

    def dsl_function_set_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            (vector_ref_1, vector_ref_2) = input_argument
            vector = self.get_current_vector(vector_ref_1)
            self.set_current_vector(vector_ref_2, vector)
            return dsl_function(input_argument)

        return dsl_function_tmp

    def dsl_function_copy(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            next_vector_ref = self.next_vector_ref(True)
            self.set_current_vector(next_vector_ref, vector)
            return dsl_function((input_argument, next_vector_ref))

        return dsl_function_tmp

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
