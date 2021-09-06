from __future__ import annotations
from numpy.testing import assert_almost_equal
import pytest
from .dsl_function import Ident
from .dsl_types import TupleType, ArrayType, BoolType, IntType, FloatType
from brainlib.vsa.mapi import MAPINumpy, MAPI, MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_xor(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(BoolType(), BoolType())) >> (
        Ident()[0] ^ Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((True, True))
    assert not dsl_function((False, False))
    assert dsl_function((True, False))
    assert dsl_function((False, True))


def test_not(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(BoolType()) >> ~Ident()
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function(True)
    assert dsl_function(False)


def test_lesser_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] < Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2))
    assert not dsl_function((1, 1))
    assert not dsl_function((2, 1))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] < Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1.0, 2.0))
    assert not dsl_function((1.0, 1.0))
    assert not dsl_function((2.0, 1.0))


def test_lesser_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] <= Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2))
    assert dsl_function((1, 1))
    assert not dsl_function((2, 1))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] <= Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1.0, 2.0))
    assert dsl_function((1.0, 1.0))
    assert not dsl_function((2.0, 1.0))


def test_greater_than(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] > Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 2))
    assert not dsl_function((1, 1))
    assert dsl_function((2, 1))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] > Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1.0, 2.0))
    assert not dsl_function((1.0, 1.0))
    assert dsl_function((2.0, 1.0))


def test_greater_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] >= Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 2))
    assert dsl_function((1, 1))
    assert dsl_function((2, 1))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] >= Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1.0, 2.0))
    assert dsl_function((1.0, 1.0))
    assert dsl_function((2.0, 1.0))


def test_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] == Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 1))
    assert not dsl_function((1, 2))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] == Ident()[1]
    )
    assert dsl_function((1.0, 1.0))
    assert not dsl_function((1.0, 2.0))


def test_not_equals(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(IntType(), IntType())) >> (
        Ident()[0] != Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert not dsl_function((1, 1))
    assert dsl_function((1, 2))
    example_dsl_operation = Ident().with_input(TupleType(FloatType(), FloatType())) >> (
        Ident()[0] != Ident()[1]
    )
    assert not dsl_function((1.0, 1.0))
    assert dsl_function((1.0, 2.0))


def test_and(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(BoolType(), BoolType())) >> (
        Ident()[0] & Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((True, True))
    assert not dsl_function((False, False))
    assert not dsl_function((True, False))
    assert not dsl_function((False, True))


def test_or(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(BoolType(), BoolType())) >> (
        Ident()[0] | Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((True, True))
    assert not dsl_function((False, False))
    assert dsl_function((True, False))
    assert dsl_function((False, True))


def test_add(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> (
        Ident()[0] + Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 3
    assert dsl_function((1, 1)) == 2
    assert dsl_function((2, 1)) == 3
    example_dsl_operation = Ident().with_input(ArrayType(FloatType())) >> (
        Ident()[0] + Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 3.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 2.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 3.0)


def test_sub(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> (
        Ident()[0] - Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == -1
    assert dsl_function((1, 1)) == 0
    assert dsl_function((2, 1)) == 1
    example_dsl_operation = Ident().with_input(ArrayType(FloatType())) >> (
        Ident()[0] - Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), -1.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 0.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 1.0)


def test_mul(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> (
        Ident()[0] * Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2)) == 2
    assert dsl_function((1, 1)) == 1
    assert dsl_function((2, 1)) == 2
    example_dsl_operation = Ident().with_input(ArrayType(FloatType())) >> (
        Ident()[0] * Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((1.0, 2.0)), 2.0)
    assert_almost_equal(dsl_function((1.0, 1.0)), 1.0)
    assert_almost_equal(dsl_function((2.0, 1.0)), 2.0)


def test_true_div(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> (
        Ident()[0] / Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((9.0, 3.0)), 3.0)
    assert_almost_equal(dsl_function((4.0, 2.1)), 4.0 / 2.1)
    assert_almost_equal(dsl_function((2.0, 2.1)), 2.0 / 2.1)


def test_floor_div(setup):
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> (
        Ident()[0] // Ident()[1]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((9.0, 3.0)), 3.0)
    assert_almost_equal(dsl_function((4.0, 2.1)), 1.0)
    assert_almost_equal(dsl_function((2.0, 2.1)), 0.0)
