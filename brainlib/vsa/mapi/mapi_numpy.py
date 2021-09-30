from typing import Dict, Hashable, Any, List, Union, Iterable
import numpy
import numpy.typing
from typing import Tuple
from brainlib.vsa.vsa_plugin import (
    VSAPluginConfig,
    VSAPluginImplementation,
    PluginDSLFunctionDef,
)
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
    BundleIdentityVector,
)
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
from scipy import spatial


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
        return type(dsl_function_def) in self.implementations.keys()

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
        assert isinstance(dsl_function_def, BindInternal)
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        assert dsl_function_def.active_io_configuration is not None
        if dsl_function_def.active_io_configuration[0] == ArrayType(UVectorType()):
            vector = numpy.prod([vector[0] for vector in vectors], axis=0)
            normalization_count = numpy.prod([vector[1] for vector in vectors])
        else:
            vector = numpy.prod(vectors, axis=0)
            normalization_count = len(vectors)
        vector = (vector, normalization_count)

        if dsl_function_def.normalize:
            vector = self._dsl_function_normalize_internal(vector)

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
        assert dsl_function_def.active_io_configuration is not None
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
        assert isinstance(dsl_function_def, BundleInternal)
        assert dsl_function_def.active_io_configuration is not None
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        if dsl_function_def.active_io_configuration[0] == ArrayType(
            UVectorType()
        ) or dsl_function_def.active_io_configuration[0] == ArrayType(
            TupleType(UVectorType(), FloatType())
        ):
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(UVectorType(), FloatType())
            ):
                normalization_count_sum = 0
                for i, vector in enumerate(vectors):
                    (
                        (
                            vector,
                            normalization_count,
                        ),
                        weight,
                    ) = vector
                    vectors[i] = vector * weight
                    normalization_count_sum += normalization_count * weight
            else:
                normalization_count_sum = 0
                for i, vector in enumerate(vectors):
                    (
                        vector,
                        normalization_count,
                    ) = vector
                    vectors[i] = vector
                    normalization_count_sum += normalization_count
        else:
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(VectorType(), FloatType())
            ):
                for i, vector in enumerate(vectors):
                    (vector, weight) = vector
                    vectors[i] = vector * weight
                normalization_count_sum = sum(vector[1] for vector in vectors)
            else:
                normalization_count_sum = len(vectors)

        vector = sum(vectors)
        vector = (vector, normalization_count_sum)
        if dsl_function_def.normalize:
            vector = self._dsl_function_normalize_internal(vector)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    OptionallyWeightedInternalVectorRef = Union[
        InternalVectorRef, Tuple[InternalVectorRef]
    ]

    def _dsl_function_bundle_internal_normalized_and_unnormalized(
        self,
        input_argument: Tuple[
            List[OptionallyWeightedInternalVectorRef],
            List[OptionallyWeightedInternalVectorRef],
        ],
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        """Resolves tuple overload with existing functionality."""
        assert isinstance(dsl_function_def, BundleInternal)
        assert dsl_function_def.active_io_configuration is not None
        assert isinstance(dsl_function_def.active_io_configuration[0], TupleType)
        (unnormalized_vector_refs, normalized_vector_refs) = input_argument
        (
            unnormalized_dsl_types,
            normalized_dsl_types,
        ) = dsl_function_def.active_io_configuration[0].dsl_types
        unnormalized_dsl_function_def = BundleInternal(
            normalize=False, new_vector=True
        ).with_input(unnormalized_dsl_types)
        normalized_dsl_function_def = BundleInternal(
            normalize=False, new_vector=True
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
            normalize=dsl_function_def.normalize, new_vector=True
        ).with_input(ArrayType(UVectorType()))
        (vector_ref, merging_vector_refs) = self._dsl_function_bundle_internal(
            [unnormalized_update_vector_ref, normalized_update_vector_ref],
            merging_dsl_function_def,
        )

        return (vector_ref, input_argument)

    def dsl_function_permutate_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            return self._dsl_function_permutate_internal(
                input_argument, dsl_function_def
            )

        return dsl_function_tmp

    def _dsl_function_permutate_internal(
        self, vector_ref: InternalVectorRef, dsl_function_def: DSLFunctionDef
    ) -> InternalVectorRef:
        assert isinstance(dsl_function_def, PermutateInternal)
        assert dsl_function_def.active_io_configuration is not None
        vector = self.get_current_vector(vector_ref)
        if dsl_function_def.active_io_configuration[0] == UVectorType():
            (
                vector,
                normalization_count,
            ) = vector
            vector = numpy.roll(vector, 1)
            vector = (vector, normalization_count)
        else:
            vector = numpy.roll(vector, 1)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(vector_ref.unnormalized)
        else:
            update_vector_ref = vector_ref
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_ref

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
        assert isinstance(dsl_function_def, UnbindInternal)
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        denominator_vectors = vectors[1:]
        assert dsl_function_def.active_io_configuration is not None
        if dsl_function_def.active_io_configuration[0] == ArrayType(UVectorType()):
            denominator_vectors.append((numpy.ones(self.config.vector_length), 1))
            denominator_vector = numpy.prod(
                [vector[0] for vector in denominator_vectors], axis=0
            )
            (
                vector,
                normalization_count,
            ) = vectors[0]
            vector = vector / denominator_vector
            denominator_normalization_count = numpy.prod(
                [vector[1] for vector in vectors[1:]]
            )
            normalization_count = normalization_count / denominator_normalization_count
            vector = (vector, normalization_count)
        else:
            denominator_vectors.append(numpy.ones(self.config.vector_length))
            denominator_vector = numpy.prod(denominator_vectors, axis=0)
            vector = vectors[0] / denominator_vector
            vector = (vector, 1)

        if dsl_function_def.normalize:
            vector = self._dsl_function_normalize_internal(vector)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def dsl_function_unbundle_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        assert isinstance(dsl_function_def, UnbundleInternal)
        assert dsl_function_def.active_io_configuration is not None
        if dsl_function_def.active_io_configuration[0].is_subtype_of(
            TupleType(DSLType(), DSLType())
        ):

            def dsl_function_tmp(input_argument: Any) -> Any:
                return dsl_function(
                    self._dsl_function_unbundle_internal_normalized_and_unnormalized(
                        input_argument, dsl_function_def
                    )
                )

        else:

            def dsl_function_tmp(input_argument: Any) -> Any:
                return dsl_function(
                    self._dsl_function_unbundle_internal(
                        input_argument, dsl_function_def
                    )
                )

        return dsl_function_tmp

    def _dsl_function_unbundle_internal(
        self,
        vector_refs: List[OptionallyWeightedInternalVectorRef],
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[InternalVectorRef, List[InternalVectorRef]]:
        assert isinstance(dsl_function_def, UnbundleInternal)
        vectors = [self.get_current_vector(vector_ref) for vector_ref in vector_refs]
        assert dsl_function_def.active_io_configuration is not None
        if dsl_function_def.active_io_configuration[0] == ArrayType(
            UVectorType()
        ) or dsl_function_def.active_io_configuration[0] == ArrayType(
            TupleType(UVectorType(), FloatType())
        ):
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(UVectorType(), FloatType())
            ):
                normalization_count_sum = 0
                for i, vector in enumerate(vectors):
                    (
                        (
                            vector,
                            normalization_count,
                        ),
                        weight,
                    ) = vector
                    vectors[i] = vector * weight
                    normalization_count_sum += normalization_count * weight
            else:
                normalization_count_sum = 0
                for i, vector in enumerate(vectors):
                    (
                        vector,
                        normalization_count,
                    ) = vector
                    vectors[i] = vector
                    normalization_count_sum += normalization_count
        else:
            if dsl_function_def.active_io_configuration[0] == ArrayType(
                TupleType(VectorType(), FloatType())
            ):
                for i, vector in enumerate(vectors):
                    (vector, weight) = vector
                    vectors[i] = vector * weight
                normalization_count_sum = sum(vector[1] for vector in vectors)
            else:
                normalization_count_sum = len(vectors)

        vector = vectors[0] - sum(vectors[1:])
        vector = (vector, normalization_count_sum)
        if dsl_function_def.normalize:
            vector = self._dsl_function_normalize_internal(vector)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_refs[0]
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_refs

    def _dsl_function_unbundle_internal_normalized_and_unnormalized(
        self,
        input_argument: Tuple[
            List[OptionallyWeightedInternalVectorRef],
            List[OptionallyWeightedInternalVectorRef],
        ],
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[
        InternalVectorRef,
        Tuple[
            List[OptionallyWeightedInternalVectorRef],
            List[OptionallyWeightedInternalVectorRef],
        ],
    ]:
        assert isinstance(dsl_function_def, UnbundleInternal)
        """Resolves tuple overload with existing functionality."""
        (unnormalized_vector_refs, normalized_vector_refs) = input_argument
        unnormalized_vector_ref = unnormalized_vector_refs[0]
        unnormalized_vector_refs[1:]
        assert dsl_function_def.active_io_configuration is not None
        assert isinstance(dsl_function_def.active_io_configuration[0], TupleType)
        (
            unnormalized_dsl_types,
            normalized_dsl_types,
        ) = dsl_function_def.active_io_configuration[0].dsl_types
        unnormalized_dsl_function_def = BundleInternal(
            normalize=False, new_vector=True
        ).with_input(unnormalized_dsl_types)
        normalized_dsl_function_def = BundleInternal(
            normalize=False, new_vector=True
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
        ).with_input(ArrayType(UVectorType()))
        (vector_ref, merging_vector_refs) = self._dsl_function_bundle_internal(
            [unnormalized_update_vector_ref, normalized_update_vector_ref],
            merging_dsl_function_def,
        )
        merging_dsl_function_def = UnbundleInternal(
            normalize=dsl_function_def.normalize, new_vector=True
        ).with_input(ArrayType(UVectorType()))
        (vector_ref, merging_vector_refs) = self._dsl_function_bundle_internal(
            [unnormalized_vector_ref, vector_ref],
            merging_dsl_function_def,
        )

        return (vector_ref, input_argument)

    def dsl_function_unpermutate_internal(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: Any) -> Any:
            return self._dsl_function_unpermutate_internal(
                input_argument, dsl_function_def
            )

        return dsl_function_tmp

    def _dsl_function_unpermutate_internal(
        self, vector_ref: InternalVectorRef, dsl_function_def: DSLFunctionDef
    ) -> InternalVectorRef:
        assert isinstance(dsl_function_def, UnpermutateInternal)
        vector = self.get_current_vector(vector_ref)
        assert dsl_function_def.active_io_configuration is not None
        if dsl_function_def.active_io_configuration[0] == UVectorType():
            (
                vector,
                normalization_count,
            ) = vector
            vector = numpy.roll(vector, -1)
            vector = (vector, normalization_count)
        else:
            vector = numpy.roll(vector, -1)

        if dsl_function_def.new_vector:
            update_vector_ref = self.next_vector_ref(dsl_function_def.normalize)
        else:
            update_vector_ref = vector_ref
            if isinstance(update_vector_ref, tuple):
                (update_vector_ref, _) = update_vector_ref

        self.set_current_vector(update_vector_ref, vector)
        return update_vector_ref, vector_ref

    def dsl_function_normalize(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        def dsl_function_tmp(input_argument: InternalVectorRef) -> Any:
            next_vector_ref = self.next_vector_ref(True)
            vector = self.get_current_vector(input_argument)
            vector = self._dsl_function_normalize_internal(vector)
            self.set_current_vector(next_vector_ref, vector)
            return dsl_function((next_vector_ref, input_argument))

        return dsl_function_tmp

    def _dsl_function_normalize_internal(
        self, vector: Tuple[numpy.typing.NDArray[numpy.intc]]
    ) -> numpy.typing.NDArray[numpy.intc]:
        """Applies a normalization operation on a vector.

        Args:
            vector: The vector to normalize.

        Returns:
            A normalized vector.
        """
        (
            vector,
            normalization_count,
        ) = vector
        return (vector / normalization_count).astype(numpy.intc)

    def dsl_function_calc_similarity(
        self, dsl_function: DSLFunction, dsl_function_def: DSLFunctionDef
    ) -> DSLFunction:
        """Calculates the cosine similarity."""
        if dsl_function_def.active_io_configuration[0].is_subtype_of(
            TupleType(UVectorType(), UVectorType())
        ):

            def dsl_function_tmp(input_argument: Any) -> Any:
                (vector_1, vector_2) = (
                    self.get_current_vector(vector_ref) for vector_ref in input_argument
                )
                similarity = self._dsl_function_calc_similarity_internal(
                    vector_1[0], vector_2[0]
                )
                return dsl_function((similarity, input_argument))

        else:

            def dsl_function_tmp(input_argument: Any) -> Any:
                (vector_1, vector_2) = (
                    self.get_current_vector(vector_ref) for vector_ref in input_argument
                )
                similarity = self._dsl_function_calc_similarity_internal(
                    vector_1, vector_2
                )
                return dsl_function((similarity, input_argument))

        return dsl_function_tmp

    def _dsl_function_calc_similarity_internal(
        self,
        vector_1: numpy.typing.NDArray[numpy.intc],
        vector_2: numpy.typing.NDArray[numpy.intc],
    ) -> float:
        return -spatial.distance.cosine(vector_1, vector_2) + 1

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
                self._dsl_function_calc_similarity_internal(
                    vector_content, self.get_current_vector(store_vector)
                ),
            )
            for store_vector in vectors
        ]
        return max(
            similarities, key=lambda vector_similarity_tuple: vector_similarity_tuple[1]
        )[0]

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

    def get_current_vector(
        self, vector_ref: Union[InternalVectorRef, Tuple[InternalVectorRef, int]]
    ) -> Union[
        numpy.typing.NDArray[numpy.intc],
        Tuple[numpy.typing.NDArray[numpy.intc], int],
        Tuple[Tuple[numpy.typing.NDArray[numpy.intc], int], int],
    ]:
        """Gets the current data of a vector

        If necessary, loads from other VSAImplementations.
        If a tuple is provided, only considers the first parameter as InternalVectorRef
        and return the second unmodified

        Args:
            vector_ref: The vector to load

        Returns:
            The loaded vector
        """

        if isinstance(vector_ref, tuple):
            vector_ref_, normalization_count = vector_ref
            return super().get_current_vector(vector_ref_), normalization_count
        else:
            return super().get_current_vector(vector_ref)
