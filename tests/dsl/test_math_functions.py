from numpy.testing import assert_almost_equal
import pytest
from math import sqrt, pi, sin, cos, ceil, floor
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry, MAPINumpy, MAPI, MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_xor(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Xor().with_input(TupleType(BoolType(), BoolType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((True, True))
    assert not dsl_function((False, False))
    assert dsl_function((True, False))
    assert dsl_function((False, True))


def test_not(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Not().with_input(BoolType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function(True)
    assert dsl_function(False)


def test_lesser_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = LesserThan().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2))
    assert not dsl_function((1, 1))
    assert not dsl_function((2, 1))
    example_dsl_operation = LesserThan().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1.0, 2.0))
    assert not dsl_function((1.0, 1.0))
    assert not dsl_function((2.0, 1.0))


def test_lesser_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = LesserEquals().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2))
    assert dsl_function((1, 1))
    assert not dsl_function((2, 1))
    example_dsl_operation = LesserEquals().with_input(
        TupleType(FloatType(), FloatType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1.0, 2.0))
    assert dsl_function((1.0, 1.0))
    assert not dsl_function((2.0, 1.0))


def test_greater_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = GreaterThan().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 2))
    assert not dsl_function((1, 1))
    assert dsl_function((2, 1))
    example_dsl_operation = GreaterThan().with_input(
        TupleType(FloatType(), FloatType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1.0, 2.0))
    assert not dsl_function((1.0, 1.0))
    assert dsl_function((2.0, 1.0))


def test_greater_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = GreaterEquals().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 2))
    assert dsl_function((1, 1))
    assert dsl_function((2, 1))
    example_dsl_operation = GreaterEquals().with_input(
        TupleType(FloatType(), FloatType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1.0, 2.0))
    assert dsl_function((1.0, 1.0))
    assert dsl_function((2.0, 1.0))


def test_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Equals().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 1))
    assert not dsl_function((1, 2))
    example_dsl_operation = Equals().with_input(TupleType(FloatType(), FloatType()))
    assert dsl_function((1.0, 1.0))
    assert not dsl_function((1.0, 2.0))


def test_not_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = NotEquals().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 1))
    assert dsl_function((1, 2))
    example_dsl_operation = NotEquals().with_input(TupleType(FloatType(), FloatType()))
    assert not dsl_function((1.0, 1.0))
    assert dsl_function((1.0, 2.0))


def test_min(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Min().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 1
    assert dsl_function((1, 1)) == 1
    assert dsl_function((2, 1)) == 1
    example_dsl_operation = Min().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 1.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 1.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 1.0)


def test_max(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Max().with_input(TupleType(IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 2
    assert dsl_function((1, 1)) == 1
    assert dsl_function((2, 1)) == 2
    example_dsl_operation = Max().with_input(TupleType(FloatType(), FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 2.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 1.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 2.0)


def test_and(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = And().with_input(TupleType(BoolType(), BoolType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((True, True))
    assert not dsl_function((False, False))
    assert not dsl_function((True, False))
    assert not dsl_function((False, True))


def test_or(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Or().with_input(TupleType(BoolType(), BoolType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((True, True))
    assert not dsl_function((False, False))
    assert dsl_function((True, False))
    assert dsl_function((False, True))


def test_add(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Add().with_input(ArrayType(IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 3
    assert dsl_function((1, 1)) == 2
    assert dsl_function((2, 1)) == 3
    example_dsl_operation = Add().with_input(ArrayType(FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 3.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 2.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 3.0)


def test_sub(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Sub().with_input(ArrayType(IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == -1
    assert dsl_function((1, 1)) == 0
    assert dsl_function((2, 1)) == 1
    example_dsl_operation = Sub().with_input(ArrayType(FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), -1.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 0.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 1.0)


def test_mul(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Mul().with_input(ArrayType(IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 2
    assert dsl_function((1, 1)) == 1
    assert dsl_function((2, 1)) == 2
    example_dsl_operation = Mul().with_input(ArrayType(FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 2.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 1.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 2.0)


def test_true_div(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = TrueDiv().with_input(ArrayType(FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((9.0, 3.0)), 3.0)
    assert_almost_equal(dsl_function((4.0, 2.1)), 4.0 / 2.1)
    assert_almost_equal(dsl_function((2.0, 2.1)), 2.0 / 2.1)


def test_floor_div(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = FloorDiv().with_input(ArrayType(FloatType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((9.0, 3.0)), 3.0)
    assert_almost_equal(dsl_function((4.0, 2.1)), 1.0)
    assert_almost_equal(dsl_function((2.0, 2.1)), 0.0)


def test_sqrt(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Sqrt().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(9.0), 3.0)
    assert_almost_equal(dsl_function(4.0), 2.0)
    assert_almost_equal(dsl_function(1.0), 1.0)
    assert_almost_equal(dsl_function(42.0), sqrt(42.0))


def test_sin(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Sin().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.0), 0.0)
    assert_almost_equal(dsl_function(pi), 0.0)
    assert_almost_equal(dsl_function(pi / 2), 1.0)
    assert_almost_equal(dsl_function(42.0), sin(42.0))


def test_cos(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Cos().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.0), 1.0)
    assert_almost_equal(dsl_function(pi), -1.0)
    assert_almost_equal(dsl_function(2 * pi), 1.0)
    assert_almost_equal(dsl_function(42.0), cos(42.0))


def test_floor(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Floor().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.5), 0.0)
    assert_almost_equal(dsl_function(1.8), 1.0)
    assert_almost_equal(dsl_function(2.0), 2.0)
    assert_almost_equal(dsl_function(42.0), floor(42.0))


def test_ceil(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ceil().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.5), 1.0)
    assert_almost_equal(dsl_function(1.2), 2.0)
    assert_almost_equal(dsl_function(2.0), 2.0)
    assert_almost_equal(dsl_function(42.0), ceil(42.0))


def test_round(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Round().with_input(FloatType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.5), 0.0)
    assert_almost_equal(dsl_function(1.2), 1.0)
    assert_almost_equal(dsl_function(2.0), 2.0)
    assert_almost_equal(dsl_function(42.0), round(42.0))


def test_alternating_round(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(FloatType()) >> Round() >> Ident() >> Round() >> Ident()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.5), 0.0)
    assert_almost_equal(dsl_function(1.2), 1.0)
    assert_almost_equal(dsl_function(2.0), 2.0)
    assert_almost_equal(dsl_function(42.0), round(42.0))
