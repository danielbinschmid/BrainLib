import numpy
import pytest
from typing import List, Tuple
import typing


@pytest.fixture
def setup():
    mapi_numpy = MAPINumpy()
    mapi = MAPI(mapi_numpy)
    return [mapi_numpy, mapi]


def test_ident_function(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(VectorType())
        >> Ident()
        >> Permutate()
        >> Ident()
        >> Permutate()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_ident_with_input(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_index_operator_incompatible(setup):
    mapi_numpy, mapi = setup
    with pytest.raises(Exception) as e_info:
        mapi.compile(Bundle()[0])
    with pytest.raises(Exception) as e_info:
        mapi.compile(Bind()[0])
    with pytest.raises(Exception) as e_info:
        mapi.compile(Permutate()[0])
    with pytest.raises(Exception) as e_info:
        Ident().with_input(ArrayType(VectorType()))[0]


def test_index_operator(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(VectorType(), VectorType()))[0]
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_operator(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(
        TupleType(TupleType(VectorType(), VectorType()), VectorType())
    )[0][0]
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(
        ((numpy.array([1, 2, 3]), numpy.array([3, 2, 1])), numpy.array([5, 6, 7]))
    )
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_index_operator_after_pipe_operator(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType(), VectorType())) >> Ident()[0]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_piping(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(
            TupleType(TupleType(VectorType(), VectorType()), VectorType())
        )
        >> Ident()[0]
        >> Ident()[0]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(
        ((numpy.array([3, 2, 1]), numpy.array([1, 2, 3])), numpy.array([1, 2, 3]))
    )
    assert not (numpy.array([3, 2, 1]) - result).any()


def test_compose_tuple_for_initial_type(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = ComposeTuple(Ident().with_input(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)


def test_piped_compose_tuple_for_initial_type(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(VectorType()) >> ComposeTuple()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)


def test_compose_tuple_out_of_ident(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(
        TupleType(VectorType(), VectorType())
    ) >> ComposeTuple(Ident()[0], Ident()[1])
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    assert not (numpy.array([1, 2, 3]) - result[1]).any()
