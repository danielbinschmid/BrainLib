import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry, MAPINumpy, MAPI, MAPIConfig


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
    assert not (numpy.array([3, 1, 2]) - dsl_function(numpy.array([1, 2, 3]))).any()
    assert not (
        numpy.array([9, 1, 2, 3, 4, 5, 6, 7, 8])
        - dsl_function(numpy.array([1, 2, 3, 4, 5, 6, 7, 8, 9]))
    ).any()


def test_bundle(setup):
    """Tests if the bundle operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([2, 4, 6]) - result).any()


def test_bind(setup):
    """Tests if the bind operation behaves as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bind().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 4, 9]) - result).any()


def test_pipe_operator_with_bundle_and_permutate(setup):
    """Tests if the bundle operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Bundle().with_input(ArrayType(VectorType())) >> Permutate()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([6, 2, 4]) - result).any()


def test_pipe_operator_permutation_chain(setup):
    """Tests if the permutate operation works using the pipe operator."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(VectorType()) >> Permutate() >> Permutate()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not (numpy.array([1, 2, 3]) - dsl_function(numpy.array([1, 2, 3]))).any()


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
    assert not (numpy.array([1, 2, 3]) - dsl_function(numpy.array([1, 2, 3]))).any()
