from typing import Dict, Hashable, Any, List, Tuple
import numpy
import numpy.typing
from scipy import spatial
from brainlib.vsa.vsa_plugin import VSAPlugin, VSAPluginConfig
from .bsc_python import BSCPython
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
)
import random
import brainlib.vsa as brainlib_vsa
from .. import InternalVectorRef


class BSCNumpy(
    BSCPython[numpy.typing.NDArray[bool], Tuple[numpy.typing.NDArray[numpy.intc], int]]
):
    """The documentation for all functions `dsl_function_` following the DSLFunctionDef refomatted in Python convention.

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
        assert isinstance(dsl_function_def, BindInternal)
        input_unnormalized = dsl_function_def.active_io_configuration == ArrayType(
            UVectorType()
        )
        new_vector = dsl_function_def.new_vector
        normalize = dsl_function_def.normalize

        def dsl_function_tmp(input_argument: List[InternalVectorRef]) -> Any:
            return dsl_function(
                self._bind_internal(
                    input_argument, input_unnormalized, normalize, new_vector
                )
            )

        return dsl_function_tmp

    def _bind_internal(
        self,
        vector_refs: List[InternalVectorRef],
        input_unnormalized: bool,
        normalize: bool,
        new_vector: bool,
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        """Binds vectors together

        Uses the sum of all vectors to calculate xor (hopefully) faster with numpy

        Args:
            vector_refs: the List of vector_refs that should be bound together
            input_unnormalized: True if the input vectors are unnormalized
            normalize: True if the result vector should be normalized
            new_vector: True if a new InternalVectorRef should be created, otherwise the first vector is updated

        Returns:
            The InternalVectorRef to the updated vector, and all input vectors
        """

        if input_unnormalized:
            vectors = [
                self._normalize_internal(vector_ref) for vector_ref in vector_refs
            ]
        else:
            vectors = [
                self.get_current_vector(vector_ref) for vector_ref in vector_refs
            ]
        vectors_sum = numpy.sum(vectors)
        normalized_result = numpy.where(vectors_sum % 2 == 0, False, True)
        if normalize:
            result = normalized_result
        else:
            result = (normalized_result.astype(numpy.intc), 1)
        if new_vector:
            update_vector_ref = self.next_vector_ref(input_unnormalized)
        else:
            update_vector_ref = vector_refs[0]
        self.set_current_vector(update_vector_ref, result)
        return update_vector_ref, vector_refs

    def dsl_function_bundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    def dsl_function_permutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, PermutateInternal)
        new_vector = dsl_function_def.new_vector
        if isinstance(dsl_function_def.active_io_configuration[0], TupleType):

            def dsl_function_tmp(input_argument: Tuple[InternalVectorRef, int]) -> Any:
                vector, count = input_argument
                return dsl_function(self._permutate_internal(vector, count, new_vector))

        else:

            def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
                return dsl_function(
                    self._permutate_internal(input_argument, 1, new_vector)
                )

        return dsl_function_tmp

    def _permutate_internal(
        self, vector_ref: InternalVectorRef, permutations: int, new_vector: bool
    ) -> Tuple[InternalVectorRef, InternalVectorRef]:
        """Permutates a vector

        Args:
            vector_ref: the ref to the vector to permutate
            permutations: how much to roll the vector
            new_vector: If true, create a new vector, otherwise updates the current vector

        Returns:
            The new vector, and the provided vector
        """
        if new_vector:
            update_vector_ref = self.next_vector_ref(vector_ref.unnormalized)
        else:
            update_vector_ref = vector_ref
        if vector_ref.unnormalized:
            vector, count = self.get_current_vector(vector_ref)
            self.set_current_vector(
                update_vector_ref, (numpy.roll(vector, permutations), count)
            )
        else:
            self.set_current_vector(
                update_vector_ref,
                numpy.roll(self.get_current_vector(vector_ref), permutations),
            )
        return update_vector_ref, vector_ref

    def dsl_function_unbind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, UnbindInternal)
        input_unnormalized = dsl_function_def.active_io_configuration == ArrayType(
            UVectorType()
        )
        new_vector = dsl_function_def.new_vector
        normalize = dsl_function_def.normalize

        def dsl_function_tmp(input_argument: List[InternalVectorRef]) -> Any:
            return dsl_function(
                self._bind_internal(
                    input_argument, input_unnormalized, normalize, new_vector
                )
            )

        return dsl_function_tmp

    def dsl_function_unbundle(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        pass

    def dsl_function_unpermutate(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, UnpermutateInternal)
        new_vector = dsl_function_def.new_vector
        if isinstance(dsl_function_def.active_io_configuration[0], TupleType):

            def dsl_function_tmp(input_argument: Tuple[InternalVectorRef, int]) -> Any:
                vector, count = input_argument
                return dsl_function(
                    self._permutate_internal(vector, -count, new_vector)
                )

        else:

            def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
                return dsl_function(
                    self._permutate_internal(input_argument, -1, new_vector)
                )

        return dsl_function_tmp

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, _: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            new_vector_ref = self.next_vector_ref(False)
            self.set_current_vector(
                new_vector_ref, self._normalize_internal(input_argument)
            )
            return dsl_function((new_vector_ref, input_argument))

        return dsl_function_tmp

    def _normalize_internal(
        self, vector_ref: InternalVectorRef
    ) -> numpy.typing.NDArray[bool]:
        """Normalizes a vector and returns the result

        Args:
            vector_ref: the ref to the vector to normalize

        Returns:
            The normalized vector (no reference)
        """
        vector, count = self.get_current_vector(vector_ref)
        return numpy.select(
            [vector < (count / 2), vector > (count / 2)],
            [False, True],
            bool(random.getrandbits(1)),
        )

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if dsl_function_def.active_io_configuration[0] == TupleType(
            UVectorType(), UVectorType()
        ):

            def dsl_function_tmp(
                input_argument: Tuple[InternalVectorRef, InternalVectorRef]
            ) -> Any:
                vector_ref_1, vector_ref_2 = input_argument
                return dsl_function(
                    self._calc_similarity_internal(
                        self._normalize_internal(vector_ref_1),
                        self._normalize_internal(vector_ref_2),
                    ),
                    vector_ref_1,
                    vector_ref_2,
                )

        else:

            def dsl_function_tmp(
                input_argument: Tuple[InternalVectorRef, InternalVectorRef]
            ) -> Any:
                vector_ref_1, vector_ref_2 = input_argument
                return dsl_function(
                    self._calc_similarity_internal(
                        self.get_current_vector(vector_ref_1),
                        self.get_current_vector(vector_ref_2),
                    )
                )

        return dsl_function_tmp

    @staticmethod
    def _calc_similarity_internal(
        vector1: numpy.typing.NDArray[bool], vector2: numpy.typing.NDArray[bool]
    ) -> float:
        """Calculates the normalized similarity of two normalized vectors

        Args:
            vector1: The first vector
            vector2: The second vector

        Returns:
            The normalized similarity, in range [-1, 1]
        """
        return -spatial.distance.hamming(vector1, vector2) * 2 + 1

    def dsl_function_random_vector(
        self, dsl_function: DSLFunction, _: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(_: Any) -> Any:
            return dsl_function(
                numpy.random.choice([True, False], self.config.vector_length)
            )

        return dsl_function_tmp

    def dsl_function_set_vector(
        self, dsl_function: DSLFunction, _: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(
            input_argument: Tuple[InternalVectorRef, InternalVectorRef]
        ) -> Any:
            vector_ref_1, vector_ref_2 = input_argument
            self.set_current_vector(vector_ref_1, self.get_current_vector(vector_ref_2))
            return dsl_function(input_argument)

        return dsl_function_tmp

    def dsl_function_copy(
        self, dsl_function: DSLFunction, _: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            new_vector_ref = self.next_vector_ref(input_argument.unnormalized)
            self.set_current_vector(
                new_vector_ref, self.get_current_vector(input_argument)
            )
            return dsl_function((new_vector_ref, input_argument))

        return dsl_function_tmp

    def internal_to_external_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def internal_to_external_unnormalized_vector(
        self, vector: Tuple[numpy.typing.NDArray[bool], int]
    ) -> Tuple[numpy.typing.NDArray[bool], int]:
        return vector

    def external_to_internal_vector(
        self, vector: numpy.typing.NDArray[numpy.intc]
    ) -> numpy.typing.NDArray[numpy.intc]:
        return vector

    def external_to_internal_unnormalized_vector(
        self, vector: Tuple[numpy.typing.NDArray[bool], int]
    ) -> Tuple[numpy.typing.NDArray[bool], int]:
        return vector

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()
