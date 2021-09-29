from numpy.testing import assert_almost_equal
import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry
from brainlib.vsa.mapi import MAPINumpy, MAPI, MAPIConfig
from brainlib.vsa.stores import AutoassociativeStoreConfig, AutoassociativeStore


@pytest.fixture
def setup():
    mapi_config = MAPIConfig(3)
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations, mapi_config)
    return [mapi.implementations[0], mapi]


def test_permutation_as_circular_shift(setup):
    """Tests if the permutate implementation using a circular shift is correct."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Permutate().with_input(UVectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([3, 1, 2]) - result).any()
    vector_ref = mapi.import_unnormalized_vector(
        numpy.array([1, 2, 3, 4, 5, 6, 7, 8, 9])
    )
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([9, 1, 2, 3, 4, 5, 6, 7, 8]) - result).any()


def test_bundle(setup):
    """Tests if the bundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, counter) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 4, 6]) - result).any()
    assert counter == 2


def test_bundle_with_normalization(setup):
    """Tests if the bundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle(normalize=True, new_vector=True).with_input(
        ArrayType(UVectorType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_bundle_with_weights(setup):
    """Tests if weighted bundling behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(
        ArrayType(TupleType(UVectorType(), FloatType()))
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([(vector_ref_1, 1), (vector_ref_2, 2)])
    (result, counter) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([3, 6, 9]) - result).any()
    assert counter == 3


def test_bundle_with_weights_and_normalization(setup):
    """Tests if weighted bundling behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle(normalize=True, new_vector=True).with_input(
        ArrayType(TupleType(UVectorType(), FloatType()))
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([(vector_ref_1, 1), (vector_ref_2, 2)])
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_bundle_tuple_overload(setup):
    """Test if the bundling unnormalized and normalized vectors works as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(
        TupleType(ArrayType(UVectorType()), ArrayType(VectorType()))
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(([vector_ref_1], [vector_ref_2]))
    (result, counter) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 4, 6]) - result).any()
    assert counter == 2


def test_bundle_tuple_overload_with_normalization(setup):
    """Test if the bundling unnormalized and normalized vectors and normalization works as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle(normalize=True, new_vector=True).with_input(
        TupleType(ArrayType(UVectorType()), ArrayType(VectorType()))
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(([vector_ref_1], [vector_ref_2]))
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_bind(setup):
    """Tests if the bind operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bind().with_input(ArrayType(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, counter) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 4, 9]) - result).any()
    assert counter == 1


def test_bind_with_normalized_vector_type(setup):
    """Tests if the bind operation behaves as expected using a normalized vector type."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bind(new_vector=True).with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, counter) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 4, 9]) - result).any()
    assert counter == 2


def test_bind_with_normalization(setup):
    """Tests if the bundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bind(normalize=True, new_vector=True).with_input(
        ArrayType(UVectorType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 4, 9]) - result).any()


def test_unpermutate_as_circular_shift(setup):
    """Tests if the unpermutate operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Unpermutate().with_input(UVectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 3, 1]) - result).any()
    vector_ref = mapi.import_unnormalized_vector(
        numpy.array([1, 2, 3, 4, 5, 6, 7, 8, 9])
    )
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 3, 4, 5, 6, 7, 8, 9, 1]) - result).any()


def test_unbundle(setup):
    """Tests if the unbundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Unbundle().with_input(ArrayType(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([3, 6, 9]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 4, 6]) - result).any()


def test_unbind(setup):
    """Tests if the unbind operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Unbind().with_input(ArrayType(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([3, 6, 9]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([3, 3, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_unbind_with_normalized_vector_type(setup):
    """Tests if the unbind operation behaves as expected using a normalized vector type."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Unbind(new_vector=True).with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_vector(numpy.array([3, 6, 9]))
    vector_ref_2 = mapi.import_vector(numpy.array([3, 3, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_unbind_with_normalization(setup):
    """Tests if the unbind operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Unbind(normalize=True, new_vector=True).with_input(
        ArrayType(UVectorType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 1, 1]) - result).any()


def test_normalize(setup):
    """Tests if the normalize operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Normalize().with_input(UVectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    (result_vector_ref, _) = dsl_function(vector_ref)
    result = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_calc_similarity(setup):
    """Tests if the similarity calculation operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = CalcSimilarity().with_input(
        TupleType(UVectorType(), UVectorType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    assert_almost_equal(dsl_function((vector_ref_1, vector_ref_2)), 1)


def test_random_vector():
    """Tests if the random vector operation behaves as expected."""
    mapi_config = MAPIConfig(vector_length=3)
    mapi_numpy = MAPINumpy(mapi_config)
    mapi = MAPI([mapi_numpy], mapi_config)
    example_dsl_operation = RandomVector()
    dsl_function = mapi.compile(example_dsl_operation)
    result_vector_ref = dsl_function()
    result = mapi.export_vector(result_vector_ref)
    assert len(result) == 3


def test_set_vector(setup):
    """Tests if the set vector operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = SetVector().with_input(
        TupleType(UVectorType(), UVectorType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([2, 6, 9]))
    (result_vector_ref_1, result_vector_ref_2) = dsl_function(
        (vector_ref_1, vector_ref_2)
    )
    result_1 = mapi.export_vector(result_vector_ref_1)
    (result_1, _) = result_1
    result_2 = mapi.export_vector(result_vector_ref_2)
    (result_2, _) = result_2
    assert result_vector_ref_1 != result_vector_ref_2
    assert not (result_1 - result_2).any()
    assert not (numpy.array([1, 2, 3]) - result_2).any()


def test_copy(setup):
    """Tests if the copy operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Copy().with_input(UVectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    (result_vector_ref_1, result_vector_ref_2) = dsl_function(vector_ref)
    result_1 = mapi.export_vector(result_vector_ref_1)
    (result_1, _) = result_1
    result_2 = mapi.export_vector(result_vector_ref_2)
    (result_2, _) = result_2
    assert result_vector_ref_1 != result_vector_ref_2
    assert not (result_1 - result_2).any()
    assert not (numpy.array([1, 2, 3]) - result_2).any()


def test_pipe_operator_with_bundle_and_permutate(setup):
    """Tests if the bundle operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(UVectorType())) >> Permutate()
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi.export_vector(result_vector_ref)
    (result, _) = result
    assert not (numpy.array([6, 2, 4]) - result).any()


def test_pipe_operator_permutation_chain(setup):
    """Tests if the permutate operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(UVectorType()) >> Permutate() >> Permutate()
    )
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    dsl_function = mapi.compile(example_dsl_operation)
    result_vector_ref = dsl_function(vector_ref)
    result = mapi.export_vector(result_vector_ref)
    (result, _) = result
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_pipe_operator_with_traversion(setup):
    """Tests if a mixed sequence of pipe operators and compositions function properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(UVectorType())
        >> Ident(Ident(Ident()))
        >> Permutate(Permutate(Permutate()))
        >> Ident(Ident())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    result = mapi.export_vector(result_vector_ref)
    (result, _) = result
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_vsa_implementation_vector_import_and_export(setup):
    """Tests VSAImplementation vector import behaviour."""
    mapi_numpy, mapi = setup
    internal_vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector = mapi.export_vector(internal_vector_ref)
    (vector, counter) = vector
    assert not (numpy.array([1, 2, 3]) - vector).any()


def test_vsa_vector_import_and_export(setup):
    """Tests VSA vector import behaviour."""
    mapi_numpy, mapi = setup
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector = mapi.export_vector(vector_ref)
    (vector, counter) = vector
    assert not (numpy.array([1, 2, 3]) - vector).any()


def test_vsa_implementation_vector_import_and_export_with_change(setup):
    """Tests VSAImplementation vector import and export behaviour."""
    mapi_numpy, mapi = setup
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    internal_vector_ref = mapi._escape_external_vector(vector_ref)
    vector = mapi_numpy.get_current_vector(internal_vector_ref)
    vector = numpy.array([2, 3, 1])
    mapi_numpy.set_current_vector(internal_vector_ref, vector)
    vector = mapi.export_vector(internal_vector_ref)
    assert not (numpy.array([2, 3, 1]) - vector).any()


def test_vsa_vector_import_and_export_with_change(setup):
    """Tests VSAImplementation vector import and export behaviour."""
    mapi_numpy, mapi = setup
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    internal_vector_ref = mapi._escape_external_vector(vector_ref)
    vector = mapi_numpy.get_current_vector(internal_vector_ref)
    vector = numpy.array([2, 3, 1])
    mapi_numpy.set_current_vector(internal_vector_ref, vector)
    vector_ref = mapi._escape_internal_vector(internal_vector_ref)
    vector = mapi.export_vector(vector_ref)
    assert not (numpy.array([2, 3, 1]) - vector).any()


def test_autoassociative_store(setup):
    """Tests the functionality of an autoassociative store"""
    mapi_numpy, mapi = setup
    store = mapi.create_plugin(AutoassociativeStoreConfig())
    assert isinstance(store, AutoassociativeStore)
    v1 = mapi.import_vector(numpy.array([1, 1, 0]))
    v2 = mapi.import_vector(numpy.array([1, 1, 1]))
    v3 = mapi.import_vector(numpy.array([0, 0, 1]))
    set_entry = mapi.compile(store.set_entry())
    set_entry(v1)
    set_entry(v2)
    set_entry(v3)
    all_entries = mapi.compile(store.all_entries())
    assert {v1, v2, v3} == set(all_entries())
    get_entry = mapi.compile(store.get_entry())
    similar_to_3 = mapi.import_vector(numpy.array([0, 0, 1]))
    assert get_entry(similar_to_3) == v3
    remove_entry = mapi.compile(store.remove_entry())
    remove_entry(v3)
    assert {v1, v2} == set(all_entries())
