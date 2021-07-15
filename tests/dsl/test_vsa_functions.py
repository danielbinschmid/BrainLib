import numpy
import pytest
from typing import List, Tuple
import typing
from ..vsa.mapi import MAPI, MAPINumpy
from brainlib.dsl import *


@pytest.fixture
def setup():
    mapi_numpy = MAPINumpy()
    mapi = MAPI(mapi_numpy)
    return [mapi_numpy, mapi]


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
