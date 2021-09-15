from typing import Dict, Hashable, Any, List, Tuple, Iterable
import numpy
import numpy.typing
from scipy import spatial
from brainlib.vsa.vsa_plugin import (
    VSAPluginConfig,
    VSAPluginImplementation,
    PluginDSLFunctionDef,
)
from .bsc import BSCConfig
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
    VectorType,
    FloatType,
    DSLType,
    BundleIdentityVector,
)
import random
import brainlib.vsa as brainlib_vsa
from .. import InternalVectorRef
from ..stores.autoassociative_store import (
    AutoassociativeStoreImplementation,
)
from ..stores.general_store import GeneralStoreImplementation
from ..stores.heteroassociative_store import (
    HeteroassociativeStoreImplementation,
)
from ..stores.store import (
    AllEntries,
    GetEntry,
    SetEntry,
    RemoveEntry,
    StoreImplementation,
)


class BSCNumpy(
    BSCPython[numpy.typing.NDArray[bool], Tuple[numpy.typing.NDArray[numpy.intc], int]]
):
    """The documentation for all functions `dsl_function_` following the DSLFunctionDef refomatted in Python convention."""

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
                AllEntries: self.dsl_function_all_entries,
                GetEntry: self.dsl_function_get_entry,
                SetEntry: self.dsl_function_set_entry,
                RemoveEntry: self.dsl_function_remove_entry,
                BundleIdentityVector: self.dsl_function_bundle_identity_vector,
            }
        )

    def supports_atomic_dsl_function_def(
        self, dsl_function_def: DSLFunctionDef
    ) -> bool:
        if isinstance(dsl_function_def, PluginDSLFunctionDef):
            return (
                dsl_function_def.plugin.id in self.plugin_implementations
                and type(dsl_function_def) in self.implementations
            )
        else:
            return type(dsl_function_def) in self.implementations

    def supports_plugin(self, plugin_config: VSAPluginConfig) -> bool:
        return super().supports_plugin(plugin_config) or plugin_config.plugin_id in [
            "AutoassociativeStore",
            "HeteroassociativeStore",
            "GeneralStore",
        ]

    def create_plugin_internal(
        self, id_: Hashable, config: VSAPluginConfig
    ) -> VSAPluginImplementation:
        if config.plugin_id == "AutoassociativeStore":
            return AutoassociativeStoreImplementation(id_, config)
        elif config.plugin_id == "HeteroassociativeStore":
            return HeteroassociativeStoreImplementation(id_, config)
        elif config.plugin_id == "GeneralStore":
            return GeneralStoreImplementation(id_, config)
        else:
            return super().create_plugin_internal(id_, config)

    def dsl_function_bind(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, BindInternal)
        input_unnormalized = dsl_function_def.active_io_configuration[0].is_subtype_of(
            ArrayType(UVectorType())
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
        vectors_sum = numpy.sum(vectors, axis=0)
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
        assert isinstance(dsl_function_def, BundleInternal)
        new_vector = dsl_function_def.new_vector
        normalize = dsl_function_def.normalize
        input_type, _ = dsl_function_def.active_io_configuration
        return self._dsl_function_bundle_internal(
            dsl_function, input_type, new_vector, normalize, False
        )

    def _dsl_function_bundle_internal(
        self,
        dsl_function: DSLFunction,
        input_type: DSLType,
        new_vector: bool,
        normalize: bool,
        subtract: bool,
    ) -> DSLFunction:
        """Compiles a BundleInternal or UnbundleInternal function

        Args:
            dsl_function: outer function
            input_type: Input type of the function to compile
            new_vector: If True, a new vector is created
            normalize: If True, the resulting vector is normalized
            subtract: If true, all vectors except the first are subtracted from the first vector
                Unnormalized vectors come before normalized vectors

        Returns:
            The compiled function
        """
        if input_type.is_subtype_of(ArrayType(VectorType())):

            def dsl_function_tmp(input_argument: List[InternalVectorRef]) -> Any:
                return (
                    dsl_function(
                        self._bundle_internal(
                            [(vector_ref, 1) for vector_ref in input_argument],
                            [],
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        elif input_type.is_subtype_of(ArrayType(UVectorType())):

            def dsl_function_tmp(input_argument: List[InternalVectorRef]) -> Any:
                return (
                    dsl_function(
                        self._bundle_internal(
                            [],
                            [(vector_ref, 1) for vector_ref in input_argument],
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        elif input_type.is_subtype_of(ArrayType(TupleType(VectorType(), FloatType()))):

            def dsl_function_tmp(
                input_argument: List[Tuple[InternalVectorRef, float]]
            ) -> Any:
                return (
                    dsl_function(
                        self._bundle_internal(
                            input_argument,
                            [],
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        elif input_type.is_subtype_of(ArrayType(TupleType(UVectorType(), FloatType()))):

            def dsl_function_tmp(
                input_argument: List[Tuple[InternalVectorRef, float]]
            ) -> Any:
                return (
                    dsl_function(
                        self._bundle_internal(
                            [],
                            input_argument,
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        elif input_type.is_subtype_of(
            TupleType(ArrayType(UVectorType()), ArrayType(VectorType()))
        ):

            def dsl_function_tmp(
                input_argument: Tuple[List[InternalVectorRef], List[InternalVectorRef]]
            ) -> Any:
                unnormalized_vector_refs, normalized_vector_refs = input_argument
                return (
                    dsl_function(
                        self._bundle_internal(
                            [(vector_ref, 1) for vector_ref in normalized_vector_refs],
                            [
                                (vector_ref, 1)
                                for vector_ref in unnormalized_vector_refs
                            ],
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        else:

            def dsl_function_tmp(
                input_argument: Tuple[
                    List[Tuple[InternalVectorRef, float]],
                    List[Tuple[InternalVectorRef, float]],
                ]
            ) -> Any:
                unnormalized_vector_refs, normalized_vector_refs = input_argument
                return (
                    dsl_function(
                        self._bundle_internal(
                            normalized_vector_refs,
                            unnormalized_vector_refs,
                            new_vector,
                            normalize,
                            subtract,
                        )
                    ),
                    input_argument,
                )

        return dsl_function_tmp

    def _bundle_internal(
        self,
        normalized_vector_refs: List[Tuple[InternalVectorRef, float]],
        unnormalized_vector_refs: List[Tuple[InternalVectorRef, float]],
        new_vector: bool,
        normalize: bool,
        subtract: bool,
    ) -> InternalVectorRef:
        """Bundles normalized and unnormalized vectors

        Args:
            normalized_vector_refs: A list of InternalVectorRef-weight-pairs, that should be bundled
            unnormalized_vector_refs: A list of InternalVectorRef-weight-pairs that should be bundled
            new_vector: If true, a new vector is created. Otherwise, the first normalized or unnormalized
                vector (depends on normalize) is taken and updated
            normalize: If true, the result is a normalized InternalVectorRef
            subtract: If true, all vectors except the first are subtracted from the first vector
                Unnormalized vectors come before normalized vectors

        Returns:
            The InternalVectorRef which holds the result
        """
        assert isinstance(self.config, BSCConfig)
        all_vectors = []
        all_weights = []
        use_float_weighting = self.config.bundle_use_float_weighting

        for vector_ref, weight in unnormalized_vector_refs:
            if not use_float_weighting:
                weight = round(weight)
            vector, count = self.get_current_vector(vector_ref)
            if weight == 1:
                all_vectors.append(vector)
            else:
                all_vectors.append(vector * weight)
            all_weights.append(weight * count)
        for vector_ref, weight in normalized_vector_refs:
            if not use_float_weighting:
                weight = round(weight)
            all_vectors.append(self.get_current_vector(vector_ref) * weight)
            all_weights.append(weight)

        if subtract:
            all_vectors[0] = all_vectors[0] * -1
            all_weights[0] *= -1

        sum_vector = numpy.sum(all_vectors, axis=0)
        weight_sum = sum(all_weights)

        if subtract:
            sum_vector *= -1
            weight_sum *= -1

        if use_float_weighting:
            sum_vector = numpy.around(sum_vector).astype(numpy.intc)
            weight_sum = round(weight_sum)
        if normalize:
            result_vector = self._calc_normalized_vector(sum_vector, weight_sum)
        else:
            result_vector = (sum_vector, weight_sum)
        if new_vector:
            update_vector_ref = self.next_vector_ref(not normalize)
        else:
            if normalize:
                update_vector_ref, _ = normalized_vector_refs[0]
            else:
                update_vector_ref, _ = unnormalized_vector_refs[0]
        self.set_current_vector(update_vector_ref, result_vector)
        return update_vector_ref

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
        input_unnormalized = dsl_function_def.active_io_configuration[0].is_subtype_of(
            ArrayType(UVectorType())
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
        assert isinstance(dsl_function_def, UnbundleInternal)
        new_vector = dsl_function_def.new_vector
        normalize = dsl_function_def.normalize
        input_type, _ = dsl_function_def.active_io_configuration
        return self._dsl_function_bundle_internal(
            dsl_function, input_type, new_vector, normalize, True
        )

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
        return self._calc_normalized_vector(vector, count)

    @staticmethod
    def _calc_normalized_vector(
        vector: numpy.typing.NDArray[numpy.intc], count: int
    ) -> numpy.typing.NDArray[bool]:
        """Normalizes the vector

        Args:
            vector: The vector part of the unnormalized vector
            count: The count part of the unnormalized vector

        Returns:
            The normalized vector
        """
        return numpy.select(
            [vector < (count / 2), vector > (count / 2)],
            [False, True],
            bool(random.getrandbits(1)),
        )

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        if dsl_function_def.active_io_configuration[0].is_subtype_of(
            TupleType(UVectorType(), UVectorType())
        ):

            def dsl_function_tmp(
                input_argument: Tuple[InternalVectorRef, InternalVectorRef]
            ) -> Any:
                vector_ref_1, vector_ref_2 = input_argument
                return dsl_function(
                    (
                        self._calc_similarity_internal(
                            self._normalize_internal(vector_ref_1),
                            self._normalize_internal(vector_ref_2),
                        ),
                        (
                            vector_ref_1,
                            vector_ref_2,
                        ),
                    )
                )

        else:

            def dsl_function_tmp(
                input_argument: Tuple[InternalVectorRef, InternalVectorRef]
            ) -> Any:
                vector_ref_1, vector_ref_2 = input_argument
                return dsl_function(
                    (
                        self._calc_similarity_internal(
                            self.get_current_vector(vector_ref_1),
                            self.get_current_vector(vector_ref_2),
                        ),
                        (
                            vector_ref_1,
                            vector_ref_2,
                        ),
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
            new_vector_ref = self.next_vector_ref(False)
            self.set_current_vector(
                new_vector_ref,
                numpy.random.choice([True, False], self.config.vector_length),
            )
            return dsl_function(new_vector_ref)

        return dsl_function_tmp

    def dsl_function_set_vector(
        self, dsl_function: DSLFunction, _: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(
            input_argument: Tuple[InternalVectorRef, InternalVectorRef]
        ) -> Any:
            vector_ref_1, vector_ref_2 = input_argument
            self.set_current_vector(vector_ref_2, self.get_current_vector(vector_ref_1))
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

    def dsl_function_all_entries(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        store = self._get_internal_store(dsl_function_def)

        def dsl_function_tmp(_: Any) -> Any:
            return dsl_function(store.handle_all_entries())

        return dsl_function_tmp

    def dsl_function_get_entry(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        store = self._get_internal_store(dsl_function_def)

        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            most_similar_vector = self._get_most_similar_vector(
                input_argument, store.get_vectors()
            )
            return dsl_function(store.handle_get_entry(most_similar_vector))

        return dsl_function_tmp

    def dsl_function_set_entry(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        store = self._get_internal_store(dsl_function_def)

        def dsl_function_tmp(input_argument: Tuple[InternalVectorRef, Any]) -> Any:
            return dsl_function(store.handle_set_entry(input_argument))

        return dsl_function_tmp

    def dsl_function_remove_entry(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        store = self._get_internal_store(dsl_function_def)

        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            most_similar_vector = self._get_most_similar_vector(
                input_argument, store.get_vectors()
            )
            return dsl_function(store.handle_remove_entry(most_similar_vector))

        return dsl_function_tmp

    def dsl_function_bundle_identity_vector(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        new_vector_ref = self.next_vector_ref(True)
        self.set_current_vector(
            new_vector_ref,
            (numpy.array([0 for _ in range(self.config.vector_length)], 0)),
        )
        return lambda input_: dsl_function(new_vector_ref)

    def _get_internal_store(
        self, dsl_function_def: DSLFunctionDef
    ) -> StoreImplementation:
        """Gets the internal store from a PluginDSLFunctionDef with a store

        Args:
            dsl_function_def: The DSLFunctionDef with the store

        Returns:
            The store
        """
        assert isinstance(dsl_function_def, PluginDSLFunctionDef)
        plugin = dsl_function_def.plugin
        store_implementation = self.plugin_implementations[plugin.id]
        assert isinstance(store_implementation, StoreImplementation)
        return store_implementation

    def _get_most_similar_vector(
        self, vector: InternalVectorRef, vectors: Iterable[InternalVectorRef]
    ) -> InternalVectorRef:
        """Gets the most similar vector of a list of vectors

        Args:
            vector: The vector to compare to
            vectors: A list of vectors

        Returns:
            The most similar vector to vector in vectors
        """

        vector_content = self.get_current_vector(vector)
        similarities = [
            (
                store_vector,
                self._calc_similarity_internal(
                    vector_content, self.get_current_vector(store_vector)
                ),
            )
            for store_vector in vectors
        ]
        return max(
            similarities, key=lambda vector_similarity_tuple: vector_similarity_tuple[1]
        )[0]

    def internal_to_external_vector(
        self, vector: numpy.typing.NDArray[bool]
    ) -> numpy.typing.NDArray[bool]:
        return vector

    def internal_to_external_unnormalized_vector(
        self, vector: Tuple[numpy.typing.NDArray[numpy.intc], int]
    ) -> Tuple[numpy.typing.NDArray[numpy.intc], int]:
        return vector

    def external_to_internal_vector(
        self, vector: numpy.typing.NDArray[bool]
    ) -> numpy.typing.NDArray[bool]:
        return vector

    def external_to_internal_unnormalized_vector(
        self, vector: Tuple[numpy.typing.NDArray[numpy.intc], int]
    ) -> Tuple[numpy.typing.NDArray[numpy.intc], int]:
        return vector

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()
