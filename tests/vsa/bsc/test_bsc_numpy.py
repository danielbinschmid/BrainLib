import numpy

from brainlib.dsl import (
    Bundle,
    TupleType,
    ArrayType,
    VectorType,
    UVectorType,
    FloatType,
    Unbundle,
    Bind,
    Unbind,
    Permutate,
    IntType,
    Unpermutate,
    CalcSimilarity,
    Copy,
    SetVector,
    RandomVector,
)
from brainlib.vsa.bsc.bsc import BSC, BSCConfig
from brainlib.vsa.bsc.bsc_numpy import BSCNumpy
from brainlib.vsa.stores import (
    AutoassociativeStoreConfig,
    AutoassociativeStore,
    HeteroassociativeStoreConfig,
    HeteroassociativeStore,
    GeneralStoreConfig,
    GeneralStore,
)


def get_bsc(bundle_use_float_weighting: bool) -> BSC:
    """Creates a new BSC instance"""
    config = BSCConfig(3, bundle_use_float_weighting=bundle_use_float_weighting)
    implementation = BSCNumpy(config)
    return BSC([implementation], config)


def test_bundle_normalized_no_normalize_new_vector():
    """Tests bundle with normalized vectors, creates a new vector, no normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([True, True, True]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))

    result_vector = dsl_function([v1, v2, v3])
    array, count = bsc.export_vector(result_vector)
    assert (array == [3, 1, 2]).all()
    assert count == 3
    assert v1 != result_vector


def test_bundle_normalized_normalize_new_vector():
    """Tests bundle with normalized vectors, new vector, normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=True, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([True, True, True]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))

    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 != result_vector


def test_bundle_normalized_normalize():
    """Tests bundle with normalized vectors, updates first vector, normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=True, new_vector=False).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([True, True, True]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))

    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 == result_vector


def test_bundle_unnormalized_no_normalize_new_vector():
    """Tests bundle with unnormalized vectors, new vector, no normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(ArrayType(UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([2, 2, 3]), 3))

    result_vector = dsl_function([v1, v2])
    array, count = bsc.export_vector(result_vector)
    assert (array == [2, 3, 5]).all()
    assert count == 5
    assert v1 != result_vector


def test_bundle_unnormalized_no_normalize():
    """Tests bundle with unnormalized vectors, updates first vector, no normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=False).with_input(ArrayType(UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([2, 2, 3]), 3))

    result_vector = dsl_function([v1, v2])
    array, count = bsc.export_vector(result_vector)
    assert (array == [2, 3, 5]).all()
    assert count == 5
    assert v1 == result_vector


def test_bundle_unnormalized_normalize_new_vector():
    """Tests bundle with unnormalized vectors, new vector, normalize"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=True, new_vector=True).with_input(ArrayType(UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([2, 2, 3]), 3))

    result_vector = dsl_function([v1, v2])
    array = bsc.export_vector(result_vector)
    assert (array == [False, True, True]).all()
    assert v1 != result_vector


def test_bundle_normalized_no_normalize_weighting():
    """Tests bundle with normalized vectors and ints as weight"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(VectorType(), FloatType()))
        )
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function([(v1, 2), (v2, 1)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [2, 1, 3]).all()
    assert count == 3


def test_bundle_normalized_no_normalize_int_weighting():
    """Tests bundle with normalized vectors and int weighting"""
    bsc = get_bsc(False)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(VectorType(), FloatType()))
        )
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function([(v1, 0.4), (v2, 0.4)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 0, 0]).all()
    assert count == 0


def test_bundle_normalized_no_normalize_float_weighting():
    """Tests bundle with normalized vectors and float weighting"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(VectorType(), FloatType()))
        )
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function([(v1, 0.4), (v2, 0.4)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 0, 1]).all()
    assert count == 1


def test_bundle_unnormalized_no_normalize_weighting():
    """Tests bundle with unnormalized vectors and ints as weight"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(UVectorType(), FloatType()))
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 0, 1]), 1))

    result_vector = dsl_function([(v1, 2), (v2, 3)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [3, 2, 7]).all()
    assert count == 7


def test_bundle_unnormalized_no_normalize_int_weighting():
    """Tests bundle with unnormalized vectors and int weighting"""
    bsc = get_bsc(False)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(UVectorType(), FloatType()))
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 0, 1]), 1))

    result_vector = dsl_function([(v1, 0.4), (v2, 0.4)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 0, 0]).all()
    assert count == 0


def test_bundle_unnormalized_no_normalize_float_weighting():
    """Tests bundle with unnormalized vectors and float weighting"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            ArrayType(TupleType(UVectorType(), FloatType()))
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 1, 1]), 1))

    result_vector = dsl_function([(v1, 0.4), (v2, 0.4)])
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 1, 1]).all()
    assert count == 1


def test_bundle_normalized_and_unnormalized():
    """Tests bundeling normalized and unnormalized vectors without weighting without normalization"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            TupleType(ArrayType(UVectorType()), ArrayType(VectorType()))
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function(([v1], [v2]))
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 2, 3]).all()
    assert count == 3


def test_bundle_normalized_and_unnormalized_weighting():
    """Tests bundeling normalized and unnormalized vectors without weighting without normalization"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bundle(normalize=False, new_vector=True).with_input(
            TupleType(
                ArrayType(TupleType(UVectorType(), FloatType())),
                ArrayType(TupleType(VectorType(), FloatType())),
            )
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 2))
    v2 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function(([(v1, 3)], [(v2, 2)]))
    array, count = bsc.export_vector(result_vector)
    assert (array == [0, 5, 8]).all()
    assert count == 8


def test_unbundle_simple_normalize():
    """Tests unbundle with an array of normalized vectors, normalizes result"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unbundle(normalize=True, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([False, False, False]))
    v3 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()


def test_unbundle_simple_no_normalize():
    """Tests unbundle with an array of normalized vectors, does not normalize result"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unbundle(normalize=False, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, True]))
    v2 = bsc.import_vector(numpy.array([False, False, False]))
    v3 = bsc.import_vector(numpy.array([False, True, True]))

    result_vector = dsl_function([v1, v2, v3])
    array, count = bsc.export_vector(result_vector)
    assert (array == [1, -1, 0]).all()
    assert count == -1


def test_unbundle_complex_no_normalize():
    """Tests unbundle with an array of unnormalized and normalized vectors, does not normalize result"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unbundle(normalize=False, new_vector=True).with_input(
            TupleType(
                ArrayType(TupleType(UVectorType(), FloatType())),
                ArrayType(TupleType(VectorType(), FloatType())),
            )
        )
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([0, 1, 2]), 3))
    v2 = bsc.import_unnormalized_vector((numpy.array([0, 2, 0]), 2))
    v3 = bsc.import_vector(numpy.array([True, False, True]))

    result_vector = dsl_function(([(v1, 2), (v2, 3)], [(v3, 4)]))
    array, count = bsc.export_vector(result_vector)
    assert (array == [-4, -4, 0]).all()
    assert count == -4


def test_bind_normalized_normalize_new_vector():
    """Tests binding normalized vectors, normalize result, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bind(normalize=True, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, True, True]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 != result_vector


def test_bind_normalized_normalize():
    """Tests binding normalized vectors, normalize result"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bind(normalize=True, new_vector=False).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, True, True]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 == result_vector


def test_bind_normalized_no_normalize_new_vector():
    """Tests binding normalized vectors, no normalize result, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bind(normalize=False, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, True, True]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function([v1, v2, v3])
    array, count = bsc.export_vector(result_vector)
    assert (array == [1, 0, 1]).all()
    assert count == 1
    assert v1 != result_vector


def test_bind_unnormalized_vectors():
    """Tests binding normalized vectors, normalize result, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Bind(normalize=True, new_vector=True).with_input(ArrayType(UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 1, 1]), 1))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 1, 0]), 1))
    v3 = bsc.import_unnormalized_vector((numpy.array([1, 0, 0]), 1))
    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 != result_vector


def test_unbind_normalized_normalize_new_vector():
    """Tests unbinding normalized vectors, normalize result, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unbind(normalize=True, new_vector=True).with_input(ArrayType(VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, True, True]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 != result_vector


def test_unbind_unnormalized_vectors():
    """Tests unbinding normalized vectors, normalize result, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unbind(normalize=True, new_vector=True).with_input(ArrayType(UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 1, 1]), 1))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 1, 0]), 1))
    v3 = bsc.import_unnormalized_vector((numpy.array([1, 0, 0]), 1))
    result_vector = dsl_function([v1, v2, v3])
    array = bsc.export_vector(result_vector)
    assert (array == [True, False, True]).all()
    assert v1 != result_vector


def test_permutate_normalized_new_vector():
    """Tests permutating a normalized vector, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Permutate(new_vector=True).with_input(VectorType()))
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function(v1)
    array = bsc.export_vector(result_vector)
    assert (array == [False, True, False]).all()
    assert v1 != result_vector


def test_permutate_normalized():
    """Tests permutating a normalized vector, update vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Permutate(new_vector=False).with_input(VectorType()))
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function(v1)
    array = bsc.export_vector(result_vector)
    assert (array == [False, True, False]).all()
    assert v1 == result_vector


def test_permutate_normalized_new_vector_variable_count():
    """Tests permutating a normalized vector with a variable permutation count"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Permutate(new_vector=True).with_input(TupleType(VectorType(), IntType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function((v1, 2))
    array = bsc.export_vector(result_vector)
    assert (array == [False, False, True]).all()
    assert v1 != result_vector


def test_permutate_unnormalized_new_vector():
    """Tests permutating an unnormalized vector, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Permutate(new_vector=True).with_input(UVectorType()))
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 2, 3]), 3))
    result_vector = dsl_function(v1)
    array, count = bsc.export_vector(result_vector)
    assert (array == [3, 1, 2]).all()
    assert count == 3
    assert v1 != result_vector


def test_unpermutate_normalized_new_vector():
    """Tests unpermutating a normalized vector, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Unpermutate(new_vector=True).with_input(VectorType()))
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function(v1)
    array = bsc.export_vector(result_vector)
    assert (array == [False, False, True]).all()
    assert v1 != result_vector


def test_unpermutate_unnormalized_new_vector():
    """Tests unpermutating an unnormalized vector, create new vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Unpermutate(new_vector=True).with_input(UVectorType()))
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 2, 3]), 3))
    result_vector = dsl_function(v1)
    array, count = bsc.export_vector(result_vector)
    assert (array == [2, 3, 1]).all()
    assert count == 3
    assert v1 != result_vector


def test_unpermutate_normalized_new_vector_variable_count():
    """Tests unpermutating a normalized vector with a variable permutation count"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        Unpermutate(new_vector=True).with_input(TupleType(VectorType(), IntType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector = dsl_function((v1, 2))
    array = bsc.export_vector(result_vector)
    assert (array == [False, True, False]).all()
    assert v1 != result_vector


def test_calculate_similarity_identical():
    """Tests that the similarity of two identical vectors is 1"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        CalcSimilarity().with_input(TupleType(VectorType(), VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    assert dsl_function((v1, v1)) == 1


def test_calculate_similarity_identical_unnormalized():
    """Tests that the similarity of two identical vectors is 1
    As BSC similarity is only defined for normalized vectors, unnormalized
    vectors which normalize to the same vector will be treated as identical"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        CalcSimilarity().with_input(TupleType(UVectorType(), UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 0, 0]), 1))
    v2 = bsc.import_unnormalized_vector((numpy.array([3, 1, 0]), 3))
    assert dsl_function((v1, v2)) == 1


def test_calculate_similarity_opposite():
    """Tests that the similarity of two opposite vectors is -1"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        CalcSimilarity().with_input(TupleType(VectorType(), VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    v2 = bsc.import_vector(numpy.array([False, True, True]))
    assert dsl_function((v1, v2)) == -1


def test_copy_normalized():
    """Test copying a normalized vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Copy().with_input(VectorType()))
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    result_vector, original_vector = dsl_function(v1)
    array = bsc.export_vector(result_vector)
    assert v1 != result_vector
    assert (array == [True, False, False]).all()


def test_copy_unnormalized():
    """Test copying an unnormalized vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(Copy().with_input(UVectorType()))
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 2, 3]), 3))
    result_vector, original_vector = dsl_function(v1)
    array, count = bsc.export_vector(result_vector)
    assert v1 != result_vector
    assert (array == [1, 2, 3]).all()
    assert count == 3


def test_set_vector_normalized():
    """Tests setting a normalized vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        SetVector().with_input(TupleType(VectorType(), VectorType()))
    )
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    v2 = bsc.import_vector(numpy.array([True, True, True]))
    value_vector, updated_vector = dsl_function((v1, v2))
    updated_array = bsc.export_vector(updated_vector)
    value_array = bsc.export_vector(value_vector)
    assert v1 == value_vector
    assert v2 == updated_vector
    assert (value_array == [True, False, False]).all()
    assert (updated_array == [True, False, False]).all()


def test_set_vector_unnormalized():
    """Tests setting an unnormalized vector"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(
        SetVector().with_input(TupleType(UVectorType(), UVectorType()))
    )
    v1 = bsc.import_unnormalized_vector((numpy.array([1, 2, 3]), 3))
    v2 = bsc.import_unnormalized_vector((numpy.array([1, 2, 1]), 5))
    value_vector, updated_vector = dsl_function((v1, v2))
    updated_array, updated_count = bsc.export_vector(updated_vector)
    value_array, value_count = bsc.export_vector(value_vector)
    assert v1 == value_vector
    assert v2 == updated_vector
    assert (value_array == [1, 2, 3]).all()
    assert (updated_array == [1, 2, 3]).all()
    assert updated_count == 3
    assert value_count == 3


def test_random_vector():
    """Tests that RandomVector creates a random vector of correct length"""
    bsc = get_bsc(True)
    dsl_function = bsc.compile(RandomVector())
    result_vector = dsl_function(None)
    array = bsc.export_vector(result_vector)
    assert len(array) == 3


def test_autoassociative_store():
    """Tests the functionality of an autoassociative store"""
    bsc = get_bsc(True)
    store = bsc.create_plugin(AutoassociativeStoreConfig())
    assert isinstance(store, AutoassociativeStore)
    v1 = bsc.import_vector(numpy.array([True, True, False]))
    v2 = bsc.import_vector(numpy.array([True, True, True]))
    v3 = bsc.import_vector(numpy.array([False, False, False]))
    set_entry = bsc.compile(store.set_entry())
    set_entry(v1)
    set_entry(v2)
    set_entry(v3)
    all_entries = bsc.compile(store.all_entries())
    assert {v1, v2, v3} == set(all_entries())
    get_entry = bsc.compile(store.get_entry())
    similar_to_3 = bsc.import_vector(numpy.array([False, False, True]))
    assert get_entry(similar_to_3) == v3
    remove_entry = bsc.compile(store.remove_entry())
    remove_entry(v3)
    assert {v1, v2} == set(all_entries())


def test_heteroassociative_store():
    """Tests the functionality of a heteroassociative store"""
    bsc = get_bsc(True)
    store = bsc.create_plugin(HeteroassociativeStoreConfig())
    assert isinstance(store, HeteroassociativeStore)
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([False, False, False]))
    v4 = bsc.import_vector(numpy.array([False, True, False]))
    set_entry = bsc.compile(store.set_entry())
    set_entry((v1, v2))
    set_entry((v3, v4))
    all_entries = bsc.compile(store.all_entries())
    assert {(v1, v2), (v3, v4)} == set(all_entries())
    get_entry = bsc.compile(store.get_entry())
    assert get_entry(v1) == (v1, v2)
    remove_entry = bsc.compile(store.remove_entry())
    assert remove_entry(v1) == (v1, v2)
    assert {(v3, v4)} == set(all_entries())


def test_general_store():
    """Tests the functionality of a general store"""
    bsc = get_bsc(True)
    store = bsc.create_plugin(GeneralStoreConfig(TupleType(VectorType(), FloatType())))
    assert isinstance(store, GeneralStore)
    v1 = bsc.import_vector(numpy.array([True, False, False]))
    v2 = bsc.import_vector(numpy.array([True, True, False]))
    v3 = bsc.import_vector(numpy.array([False, False, False]))
    v4 = bsc.import_vector(numpy.array([False, True, False]))
    set_entry = bsc.compile(store.set_entry())
    set_entry((v1, (v2, 1)))
    set_entry((v3, (v4, 2)))
    all_entries = bsc.compile(store.all_entries())
    assert {(v1, (v2, 1)), (v3, (v4, 2))} == set(all_entries())
    get_entry = bsc.compile(store.get_entry())
    assert get_entry(v1) == (v1, (v2, 1))
    remove_entry = bsc.compile(store.remove_entry())
    assert remove_entry(v1) == (v1, (v2, 1))
    assert {(v3, (v4, 2))} == set(all_entries())
