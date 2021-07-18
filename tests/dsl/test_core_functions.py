import numpy
import pytest
from typing import List, Tuple
import typing
from ..vsa.mapi import MAPI, MAPINumpyDef
from brainlib.dsl import *
from brainlib.vsa import VSAPluginRegistry


@pytest.fixture
def setup():
    registry = VSAPluginRegistry()
    registry.register_implementation(MAPINumpyDef())
    mapi = MAPI(registry)
    return [mapi._implementation, mapi]


def test_ident_function(setup):
    """Tests if multiple ident functions are working in a chain."""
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
    """Tests DSLFunctionDef header for DSLType."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_index_operator_incompatible(setup):
    """Tests if unnecessary use of index operator raises an exception a expected."""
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
    """Tests index operator usage with DSLFunctionDef header."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(VectorType(), VectorType()))[0]
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_operator(setup):
    """Tests if index operator chaining works properly."""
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
    """Tests if the header DSLType is propagated correctly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType(), VectorType())) >> Ident()[0]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_piping(setup):
    """Tests if repeated index piping works as expected."""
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
    """Tests if wrapping a simple type with a tuple works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = ComposeTuple(Ident().with_input(VectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_initial_type(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(VectorType()) >> ComposeTuple()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_indexed_value(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType())) >> Ident()[0] >> ComposeTuple()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_initial_type_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(VectorType()) >> ComposeTuple(Ident())
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_initial_type_and_indexed_value_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(VectorType())) >> ComposeTuple(
        Ident()[0]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_compose_tuple_out_of_ident(setup):
    """Tests if the composition of tuple indices works properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType())) >> Ident()[0] >> ComposeTuple()
    )
    example_dsl_operation2 = Ident().with_input(
        TupleType(VectorType())
    ) >> ComposeTuple(Ident()[0])
    print(example_dsl_operation.composition_to_list())
    print(example_dsl_operation2.composition_to_list())
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    print(result)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    # TODO: solve by compilation
    # assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_python_function(setup):
    """Tests if a Python function can be called using the DSL."""

    pass
