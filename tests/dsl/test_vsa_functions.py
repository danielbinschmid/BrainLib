import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry
from brainlib.vsa.mapi import MAPINumpy, MAPI, MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_permutation_as_circular_shift(setup):
    """Tests if the permutate implementation using a circular shift is correct."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Permutate().with_input(VectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([3, 1, 2]) - result).any()
    vector_ref = mapi_numpy.import_vector(numpy.array([1, 2, 3, 4, 5, 6, 7, 8, 9]))
    result_vector_ref = dsl_function(vector_ref)
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([9, 1, 2, 3, 4, 5, 6, 7, 8]) - result).any()


def test_bundle(setup):
    """Tests if the bundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([2, 4, 6]) - result).any()


def test_bind(setup):
    """Tests if the bind operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bind().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([1, 4, 9]) - result).any()


def test_pipe_operator_with_bundle_and_permutate(setup):
    """Tests if the bundle operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(VectorType())) >> Permutate()
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function([vector_ref_1, vector_ref_2])
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([6, 2, 4]) - result).any()


def test_pipe_operator_permutation_chain(setup):
    """Tests if the permutate operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(VectorType()) >> Permutate() >> Permutate()
    )
    vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    dsl_function = mapi.compile(example_dsl_operation)
    result_vector_ref = dsl_function(vector_ref_1)
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_pipe_operator_with_traversion(setup):
    """Tests if a mixed sequence of pipe operators and compositions function properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(VectorType())
        >> Ident(Ident(Ident()))
        >> Permutate(Permutate(Permutate()))
        >> Ident(Ident())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref_1)
    result = mapi_numpy.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_vsa_implementation_vector_import_and_export(setup):
    """Tests VSAImplementation vector import behaviour."""
    mapi_numpy, mapi = setup
    internal_vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    vector_1 = mapi_numpy.export_vector(internal_vector_ref_1)
    assert not (numpy.array([1, 2, 3]) - vector_1).any()


def test_vsa_vector_import_and_export(setup):
    """Tests VSA vector import behaviour."""
    mapi_numpy, mapi = setup
    vector_ref_1 = mapi.import_vector(numpy.array([1, 2, 3]))
    vector_1 = mapi.export_vector(vector_ref_1)
    assert not (numpy.array([1, 2, 3]) - vector_1).any()


def test_vsa_implementation_vector_import_and_export_with_change(setup):
    """Tests VSAImplementation vector import and export behaviour."""
    mapi_numpy, mapi = setup
    internal_vector_ref_1 = mapi_numpy.import_vector(numpy.array([1, 2, 3]))
    vector_1 = mapi_numpy.get_current_vector(internal_vector_ref_1)
    vector_1 = numpy.array([2, 3, 1])
    mapi_numpy.set_current_vector(internal_vector_ref_1, vector_1)
    vector_1 = mapi_numpy.export_vector(internal_vector_ref_1)
    assert not (numpy.array([2, 3, 1]) - vector_1).any()


def test_vsa_vector_import_and_export_with_change(setup):
    """Tests VSAImplementation vector import and export behaviour."""
    mapi_numpy, mapi = setup
    vector_ref_1 = mapi.import_vector(numpy.array([1, 2, 3]))
    internal_vector_ref_1 = mapi._escape_external_vector(vector_ref_1)
    vector_1 = mapi_numpy.get_current_vector(internal_vector_ref_1)
    vector_1 = numpy.array([2, 3, 1])
    mapi_numpy.set_current_vector(internal_vector_ref_1, vector_1)
    vector_ref_1 = mapi._escape_internal_vector(internal_vector_ref_1)
    vector_1 = mapi.export_vector(vector_ref_1)
    assert not (numpy.array([2, 3, 1]) - vector_1).any()
