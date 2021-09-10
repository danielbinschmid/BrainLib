from typing import Dict, Hashable, Any, List, Union

import numpy
import numpy.typing
from typing import Tuple
from dataclasses import dataclass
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
from .. import InternalVectorRef, VSAPythonImplementation, TVector, TUnnormalizedVector


@dataclass
class _ExtendedInternalVectorRef:
    """Saves vector ref with associated misc information."""

    ref: InternalVectorRef
    """The original vector """

    weight: float
    """An optional weight. Default is 1."""

    normalization_count: int
    """Approximately how many other vector reference this reference consists of. Default is 1."""

    def get_current_vector(
        self, implementation: VSAPythonImplementation
    ) -> Union[TVector, TUnnormalizedVector]:
        return implementation.get_current_vector(self)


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
                UnbindInternal: self.dsl_function_unbind,
                UnbundleInternal: self.dsl_function_unbundle,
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
        raw_vector_refs = vector_refs
        if dsl_function_def.active_io_configuration[0].is_subtype_of(
            ArrayType(TupleType(DSLType(), FloatType()))
        ):
            vectors = [
                (self.get_current_vector(vector_ref[0]), vector_ref[1])
                for vector_ref in vector_refs
            ]
        else:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in vector_refs
            ]
        print(dsl_function_def.active_io_configuration[0].dsl_type)
        if dsl_function_def.active_io_configuration[0] == ArrayType(
            UVectorType()
        ) or dsl_function_def.active_io_configuration[0] == ArrayType(
            TupleType(UVectorType(), FloatType())
        ):
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(UVectorType(), FloatType())
            ):

                vectors = [vector[0] * vector[1] for vector in vectors]
            vector = sum(vectors)
            if dsl_function_def.normalize:
                normalization_count = len(vectors)
                normalization_countless_vector = vector / normalization_count
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                vector = (normalization_countless_vector, normalization_count)
        else:
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(VectorType(), FloatType())
            ):
                vectors = [
                    (vector[0][0] * vector[1], vector[0][1]) for vector in vectors
                ]
            if dsl_function_def.normalize:
                normalization_count = sum(vector[1] for vector in vectors)
                weighted_normalization_countless_vectors = [
                    (vector[0] * (normalization_count / vector[1]))
                    for vector in vectors
                ]
                normalization_countless_vector = numpy.sum(
                    weighted_normalization_countless_vectors
                )
                normalization_countless_vector = normalization_countless_vector.astype(
                    numpy.intc
                )
                vector = (normalization_countless_vector, normalization_count)
            else:
                vectors = [vector[0] for vector in vectors]
                vector = sum(vectors)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def _dsl_function_bundle_internal_normalized_and_unnormalized(
        self,
        input_argument: Tuple[List[Any], List[Any]],
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        (unnormalized_vector_refs, normalized_vector_refs) = input_argument
        (
            unnormalized_dsl_types,
            normalized_dsl_types,
        ) = dsl_function_def.active_io_configuration[0].dsl_types
        unnormalized_dsl_function_def = BundleInternal(
            unnormalized_dsl_types, new_vector=True
        )
        normalized_dsl_function_def = BundleInternal(
            normalized_dsl_types, normalize=True, new_vector=True
        )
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
        unnormalized_update_vector = self.get_current_vector(
            unnormalized_update_vector_ref
        )
        normalized_update_vector = self.get_current_vector(normalized_update_vector_ref)
        (
            normalization_countless_vector,
            normalization_count,
        ) = normalized_update_vector
        normalization_count += 1
        weighted_unnormalized_update_vector = unnormalized_update_vector * (
            normalization_count / 1
        )
        weighted_unnormalized_update_vector = (
            weighted_unnormalized_update_vector.astype(numpy.intc)
        )
        weighted_normalization_countless_vector = normalization_countless_vector * (
            normalization_count / (normalization_count - 1)
        )
        weighted_normalization_countless_vector = (
            weighted_normalization_countless_vector.astype(numpy.intc)
        )
        normalization_countless_vector = sum(
            [
                weighted_unnormalized_update_vector,
                weighted_normalization_countless_vector,
            ]
        )
        return normalization_countless_vector, input_argument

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
                return dsl_function((next_vector_ref, input_argument))
            else:
                self.set_current_vector(input_argument[0], vectors[0])
                return dsl_function((input_argument[0], input_argument))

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
