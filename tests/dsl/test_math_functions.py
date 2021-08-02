import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa import VSAPluginRegistry, MAPINumpyDef, MAPI


@pytest.fixture
def setup():
    registry = VSAPluginRegistry()
    registry.register_implementation(MAPINumpyDef())
    mapi = MAPI(registry)
    return [mapi._implementation, mapi]


def test_xor(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Xor().with_input(TupleType(BoolType(), BoolType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(True, True) == False
    assert dsl_function(False, False) == False
    assert dsl_function(True, False) == True
    assert dsl_function(False, True) == True


def test_not(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Xor().with_input(TupleType(BoolType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(True) == False
    assert dsl_function(False) == True


def test_lesser_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = LesserThan().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1, 2) == True
    assert dsl_function(1, 1) == False
    assert dsl_function(2, 1) == False
    example_dsl_operation = LesserThan().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1.0, 2.0) == True
    assert dsl_function(1.0, 1.0) == False
    assert dsl_function(2.0, 1.0) == False


def test_lesser_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = LesserEquals().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1, 2) == True
    assert dsl_function(1, 1) == True
    assert dsl_function(2, 1) == False
    example_dsl_operation = LesserEquals().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1.0, 2.0) == True
    assert dsl_function(1.0, 1.0) == True
    assert dsl_function(2.0, 1.0) == False


def test_greater_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = GreaterThan().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1, 2) == False
    assert dsl_function(1, 1) == False
    assert dsl_function(2, 1) == True
    example_dsl_operation = GreaterThan().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1.0, 2.0) == False
    assert dsl_function(1.0, 1.0) == False
    assert dsl_function(2.0, 1.0) == True


def test_greater_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = GreaterThan().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1, 2) == False
    assert dsl_function(1, 1) == True
    assert dsl_function(2, 1) == True
    example_dsl_operation = GreaterThan().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(1.0, 2.0) == False
    assert dsl_function(1.0, 1.0) == True
    assert dsl_function(2.0, 1.0) == True


def test_equals(setup):
    pass


def test_not_equals(setup):
    pass


def test_min(setup):
    pass


def test_max(setup):
    pass


def test_and(setup):
    pass


def test_or(setup):
    pass


def test_add(setup):
    pass


def test_sub(setup):
    pass


def test_mul(setup):
    pass


def test_true_div(setup):
    pass


def test_floor_div(setup):
    pass


def test_sqrt(setup):
    pass


def test_sin(setup):
    pass


def test_cos(setup):
    pass


def test_floor(setup):
    pass


def test_ceil(setup):
    pass


def test_round(setup):
    pass
