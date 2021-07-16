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


def test_dsl_composition_check():
    """Tests if incompatible DSLType headers raise an exception as expected."""
    Permutate(Permutate().with_input(VectorType()))
    Permutate(Bundle().with_input(ArrayType(VectorType())))
    with pytest.raises(Exception) as e_info:
        Bundle().with_input(ArrayType(IntType()))
    with pytest.raises(Exception) as e_info:
        Bind().with_input(ArrayType(IntType()))
    with pytest.raises(Exception) as e_info:
        Permutate().with_input(ArrayType(IntType()))


def test_multi_io_configuration():
    """Tests if `active_io_configuration` is chosen correctly out of multiple `io_configurations`."""
    Equals().with_input(TupleType(IntType(), IntType())) >> Not()
    Equals().with_input(TupleType(FloatType(), FloatType())) >> Not()
    Equals().with_input(TupleType(FloatType(), IntType())) >> Not()


def test_dsl_function_def_type_safety(setup):
    """Tests if composed DSL function definitions are type safe."""
    with pytest.raises(Exception) as e_info:
        ComposeTuple(VectorType())
    with pytest.raises(Exception) as e_info:
        ComposeArray(VectorType())
    with pytest.raises(Exception) as e_info:
        Bundle(TupleType(VectorType(), VectorType()))
