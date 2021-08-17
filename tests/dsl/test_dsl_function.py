import pytest
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry, MAPINumpyDef, MAPI, MAPIConfig
from brainlib.mapi_python import MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpyDef().create_implementation(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi._implementation, mapi]


def test_dsl_composition_check():
    """Tests if incompatible DSLType headers raise an exception as expected."""
    Permutate(Permutate().with_input(VectorType()))
    Permutate(Bundle().with_input(ArrayType(VectorType())))
    with pytest.raises(Exception):
        Bundle().with_input(ArrayType(IntType()))
    with pytest.raises(Exception):
        Bind().with_input(ArrayType(IntType()))
    with pytest.raises(Exception):
        Permutate().with_input(ArrayType(IntType()))


def test_multi_io_configuration():
    """Tests if `active_io_configuration` is chosen correctly out of multiple `io_configurations`."""
    Equals().with_input(TupleType(IntType(), IntType())) >> Not()
    Equals().with_input(TupleType(FloatType(), FloatType())) >> Not()
    Equals().with_input(TupleType(FloatType(), IntType())) >> Not()


def test_dsl_function_def_type_safety(setup):
    """Tests if composed DSL function definitions are type safe."""
    with pytest.raises(Exception):
        ComposeTuple(VectorType())
    with pytest.raises(Exception):
        ComposeArray(VectorType())
    with pytest.raises(Exception):
        Bundle(TupleType(VectorType(), VectorType()))
