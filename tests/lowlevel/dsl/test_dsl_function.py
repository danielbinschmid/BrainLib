import numpy
import pytest
from typing import List, Tuple
import typing


def test_dsl_composition_check(setup):
    Permutate(Permutate().with_input(VectorType()))
    Permutate(Bundle().with_input(ArrayType(VectorType())))
    with pytest.raises(Exception) as e_info:
        Bundle().with_input(ArrayType(IntType()))
    with pytest.raises(Exception) as e_info:
        Bind().with_input(ArrayType(IntType()))
    with pytest.raises(Exception) as e_info:
        Permutate().with_input(ArrayType(IntType()))


def test_multi_io_configuration(setup):
    Equals().with_input(TupleType(IntType(), IntType())) >> Not()
    Equals().with_input(TupleType(FloatType(), FloatType())) >> Not()
    Equals().with_input(TupleType(FloatType(), IntType())) >> Not()
