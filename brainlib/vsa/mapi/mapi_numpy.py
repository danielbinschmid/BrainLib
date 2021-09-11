from typing import Dict, Hashable, Any, List

import numpy
import numpy.typing
from typing import Tuple
from brainlib.vsa.vsa_plugin import VSAPlugin, VSAPluginConfig
from .mapi_python import MAPIPython
from brainlib.dsl import (
    DSLFunctionDef,
    DSLFunction,
    Normalize,
    RandomVector,
    SetVector,
    Copy,
    TupleType,
    UVectorType,
    BindInternal,
    BundleInternal,
    PermutateInternal,
    UnbindInternal,
    UnbundleInternal,
    UnpermutateInternal,
    ArrayType,
    CalcSimilarityInternal,
    VectorType,
    FloatType,
    DSLType,
)
import brainlib.vsa as brainlib_vsa
from .. import InternalVectorRef


class MAPINumpy(
    MAPIPython[
        numpy.typing.NDArray[numpy.intc], Tuple[numpy.typing.NDArray[numpy.intc], int]
    ]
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
                BindInternal: self.dsl_function_bind_internal,
                BundleInternal: self.dsl_function_bundle_internal,
                PermutateInternal: self.dsl_function_permutate_internal,
                UnbindInternal: self.dsl_function_unbind_internal,
                UnbundleInternal: self.dsl_function_unbundle_internal,
                UnpermutateInternal: self.dsl_function_unpermutate_internal,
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

    def dsl_function_bind_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, BindInternal)

        def dsl_function_tmp(input_argument: Any) -> Any:
            return dsl_function(
                self._dsl_function_bind_internal(input_argument, dsl_function_def)
            )

        return dsl_function_tmp

    def _dsl_function_bind_internal(
        self, vector_refs: List[InternalVectorRef], dsl_function_def: DSLFunctionDef
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        """Binds vectors together

        Uses the sum of all vectors for calculation (hopefully) faster with numpy

        Args:
            vector_refs: the List of vector_refs that should be bound together
            input_unnormalized: True if the input vectors are unnormalized
            dsl_function_def: The associated DSLFunctionDef

        Returns:
            The InternalVectorRef to the updated vector, and all input vectors
        """
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        if dsl_function_def.active_io_configuration[0] == ArrayType(UVectorType()):
            vector = numpy.multiply(*vectors)
            if dsl_function_def.normalize:
                normalization_count = len(vectors)
                normalization_countless_vector = vector / normalization_count
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                vector = (normalization_countless_vector, normalization_count)
        else:
            if dsl_function_def.normalize:
                normalization_count = numpy.prod(vector[1] for vector in vectors)
                weighted_normalization_countless_vector = [
                    vector[0] * (normalization_count / vector[1]) for vector in vectors
                ]
                normalization_countless_vector = numpy.multiply(
                    *weighted_normalization_countless_vector
                )
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                vector = (normalization_countless_vector, normalization_count)
            else:
                vectors = [vector[0] for vector in vectors]
                vector = numpy.multiply(*vectors)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def dsl_function_bundle_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, BundleInternal)
        if dsl_function_def.active_io_configuration[0].is_subtype_of(
            TupleType(DSLType(), DSLType())
        ):

            def dsl_function_tmp(input_argument: Any) -> Any:
                return dsl_function(
                    self._dsl_function_bundle_internal_normalized_and_unnormalized(
                        input_argument, dsl_function_def
                    )
                )

        else:

            def dsl_function_tmp(input_argument: Any) -> Any:
                return dsl_function(
                    self._dsl_function_bundle_internal(input_argument, dsl_function_def)
                )

        return dsl_function_tmp

    def _dsl_function_bundle_internal(
        self, vector_refs: List[Any], dsl_function_def: DSLFunctionDef
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        if dsl_function_def.active_io_configuration[0] == ArrayType(
            UVectorType()
        ) or dsl_function_def.active_io_configuration[0] == ArrayType(
            TupleType(UVectorType(), FloatType())
        ):
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(UVectorType(), FloatType())
            ):
                normalization_count = 0
                for i, vector in enumerate(vectors):
                    (vector, weight) = vector
                    vectors[i] = vector * weight
                    normalization_count += weight
            else:
                normalization_count = len(vectors)
            print(vectors)
            vector = sum(vectors)
            if dsl_function_def.normalize:
                normalization_countless_vector = vector / normalization_count
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                normalization_count = int(normalization_count)
                vector = (normalization_countless_vector, normalization_count)
        else:
            normalization_count_sum = 0
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(VectorType(), FloatType())
            ):
                for i, vector in enumerate(vectors):
                    print(vector)
                    (
                        (
                            normalization_countless_vector,
                            normalization_count,
                        ),
                        weight,
                    ) = vector
                    vectors[i] = (
                        normalization_countless_vector * weight,
                        normalization_count,
                    )
                    normalization_count_sum += normalization_count
            else:
                for vector in vectors:
                    (
                        normalization_countless_vector,
                        normalization_count,
                    ) = vector
                    normalization_count_sum += normalization_count
            if dsl_function_def.normalize:
                for i, vector in enumerate(vectors):

                    (
                        normalization_countless_vector,
                        normalization_count,
                    ) = vector
                    vectors[i] = normalization_countless_vector * (
                        normalization_count / normalization_count_sum
                    )
                vector = sum(vectors)
                vector = normalization_countless_vector.astype(numpy.intc)
                vector = (normalization_countless_vector, normalization_count)
            else:
                vector = sum(vector[0] for vector in vectors)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def _dsl_function_bundle_internal_normalized_and_unnormalized(
        self,
        input_argument: Tuple[List[Any], List[Any]],
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        """Resolves tuple overload with existing functionality."""
        (unnormalized_vector_refs, normalized_vector_refs) = input_argument
        (
            unnormalized_dsl_types,
            normalized_dsl_types,
        ) = dsl_function_def.active_io_configuration[0].dsl_types
        unnormalized_dsl_function_def = BundleInternal(
            normalize=dsl_function_def.normalize, new_vector=True
        ).with_input(unnormalized_dsl_types)
        normalized_dsl_function_def = BundleInternal(
            normalize=dsl_function_def.normalize, new_vector=True
        ).with_input(normalized_dsl_types)
        (
            unnormalized_update_vector_ref,
            unnormalized_vector_refs,
        ) = self._dsl_function_bundle_internal(
            unnormalized_vector_refs, unnormalized_dsl_function_def
        )
        (
            normalized_update_vector_ref,
            normalized_vector_refs,
        ) = self._dsl_function_bundle_internal(
            normalized_vector_refs, normalized_dsl_function_def
        )

        merging_dsl_function_def = BundleInternal(
            normalize=False, new_vector=True
        ).with_input(ArrayType(TupleType(VectorType(), FloatType())))
        if dsl_function_def.normalize:
            (
                _,
                unnormalized_normalization_count,
            ) = self.get_current_vector(unnormalized_update_vector_ref)
            (
                _,
                normalized_normalization_count,
            ) = self.get_current_vector(normalized_update_vector_ref)
            normalization_count = (
                unnormalized_normalization_count + normalized_normalization_count
            )
            (vector_ref, merging_vector_refs) = self._dsl_function_bundle_internal(
                [
                    (
                        unnormalized_update_vector_ref,
                        unnormalized_normalization_count / normalization_count,
                    ),
                    (
                        normalized_update_vector_ref,
                        normalized_normalization_count / normalization_count,
                    ),
                ],
                merging_dsl_function_def,
            )
        else:
            normalization_count = sum(
                self.get_current_vector(normalized_vector_ref)[1]
                for normalized_vector_ref in normalized_vector_refs
            )
            unnormalized_update_vector = self.get_current_vector(
                unnormalized_update_vector_ref
            )
            unnormalized_update_vector_ref.unnormalized = False
            self.set_current_vector(
                unnormalized_update_vector_ref,
                (unnormalized_update_vector, 1),
            )
            normalized_update_vector = self.get_current_vector(
                normalized_update_vector_ref
            )
            normalized_update_vector_ref.unnormalized = False
            self.set_current_vector(
                normalized_update_vector_ref,
                (normalized_update_vector, 1),
            )
            (vector_ref, merging_vector_refs) = self._dsl_function_bundle_internal(
                [
                    (
                        unnormalized_update_vector_ref,
                        len(unnormalized_vector_refs),
                    ),
                    (
                        normalized_update_vector_ref,
                        normalization_count,
                    ),
                ],
                merging_dsl_function_def,
            )

        return vector_ref, input_argument

    def dsl_function_permutate_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, 1)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function((next_vector_ref, input_argument))
            else:
                self.set_current_vector(input_argument, vector)
                return dsl_function((input_argument, input_argument))

        return dsl_function_tmp

    def dsl_function_unbind_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, UnbindInternal)

        def dsl_function_tmp(input_argument: Any) -> Any:
            return dsl_function(
                self._dsl_function_unbind_internal(input_argument, dsl_function_def)
            )

        return dsl_function_tmp

    def _dsl_function_unbind_internal(
        self, vector_refs: List[Any], dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        """Unbinds vectors together

        Uses the sum of all vectors for calculation (hopefully) faster with numpy

        Args:
            vector_refs: the List of vector_refs that should be bound together
            input_unnormalized: True if the input vectors are unnormalized
            dsl_function_def: The associated DSLFunctionDef

        Returns:
            The InternalVectorRef to the updated vector, and all input vectors
        """
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        if dsl_function_def.active_io_configuration[0] == ArrayType(UVectorType()):
            vector = self._calculate_vector_division(vectors)
            if dsl_function_def.normalize:
                normalization_count = len(vectors)
                normalization_countless_vector = vector * normalization_count
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                vector = (normalization_countless_vector, normalization_count)
        else:
            if dsl_function_def.normalize:
                normalization_count = numpy.prod(vector[1] for vector in vectors)
                weighted_normalization_countless_vectors = [
                    vector[0] * (normalization_count / vector[1]) for vector in vectors
                ]
                normalization_countless_vector = self._calculate_vector_division(
                    weighted_normalization_countless_vectors
                )
                vector = (normalization_countless_vector, normalization_count)
            else:
                vectors = [vector[0] for vector in vectors]
                vector = self._calculate_vector_division(vectors)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def _calculate_vector_division(
        self,
        vectors: numpy.typing.NDArray[numpy.intc],
    ) -> numpy.typing.NDArray[numpy.intc]:
        """Calculates the vector division and pads with ones if necessary to realize a unit mulitplication.

        Args:
            vectors: The vectors to apply the division on.

        Returns:
            A result vector.
        """
        denominator_vectors = vectors[1:]
        vector_length = len(vectors[0])
        denominator_vectors.append(numpy.ones(vector_length))
        denominator_vector = numpy.multiply(*denominator_vectors)
        vector = vectors[0] / denominator_vector
        return vector.astype(numpy.intc)

    def dsl_function_unbundle_internal(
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
                return dsl_function((next_vector_ref, input_argument))
            else:
                self.set_current_vector(input_argument[0], vectors[0])
                return dsl_function((input_argument[0], input_argument))

        return dsl_function_tmp

    def dsl_function_unpermutate_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            vector = self.get_current_vector(input_argument)
            vector = numpy.roll(vector, -1)
            if dsl_function_def.new_vector:
                next_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
                self.set_current_vector(next_vector_ref, vector)
                return dsl_function((next_vector_ref, input_argument))
            else:
                self.set_current_vector(input_argument, vector)
                return dsl_function((input_argument, input_argument))

        return dsl_function_tmp

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            new_vector_ref = self.next_vector_ref(True)
            vector = self.get_current_vector(input_argument)
            self.set_current_vector(new_vector_ref, vector)
            return dsl_function((new_vector_ref, input_argument))

        return dsl_function_tmp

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
            return dsl_function((similarity, input_argument))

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
        self, vector: Tuple[numpy.typing.NDArray[numpy.intc], int]
    ) -> Tuple[numpy.typing.NDArray[numpy.intc], int]:
        return vector

    def external_to_internal_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def external_to_internal_unnormalized_vector(
        self, vector: Tuple[numpy.typing.NDArray[numpy.intc], int]
    ) -> Tuple[numpy.typing.NDArray[numpy.intc], int]:
        return vector

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()
