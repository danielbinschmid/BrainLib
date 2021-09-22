import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa import DSLFunctionRegistry, MAPI, MAPIConfig, MAPINumpy


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_type_conversion(setup):
    """Tests if numpy types are mapped correctly to DSLTypes."""
    mapi_numpy, mapi = setup
    sample_type = mapi_numpy._match_type(IntType())
    assert str(sample_type) == numpy.intc.__name__
    sample_type = mapi_numpy._match_type(FloatType())
    assert str(sample_type) == numpy.single.__name__
    sample_type = mapi_numpy._match_type(
        TupleType(IntType(), TupleType(IntType()), FloatType())
    )
    assert (
        str(sample_type)
        == "typing.Tuple[ForwardRef('"
        + numpy.intc.__name__
        + "'), typing.Tuple[ForwardRef('"
        + numpy.intc.__name__
        + "')], ForwardRef('"
        + numpy.single.__name__
        + "')]"
    )
    sample_type = mapi_numpy._match_type(
        TupleType(ArrayType(IntType()), TupleType(IntType()), FloatType())
    )
    assert (
        str(sample_type)
        == "typing.Tuple[typing.List[ForwardRef('"
        + numpy.intc.__name__
        + "')], typing.Tuple[ForwardRef('"
        + numpy.intc.__name__
        + "')], ForwardRef('"
        + numpy.single.__name__
        + "')]"
    )


def test_dsl_type_equality(setup):
    """Tests correctness of DSLType equality."""
    assert not DSLType() == IntType()
    assert not IntType() == FloatType()
    assert not ArrayType(FloatType()) == ArrayType(IntType())
    assert not TupleType(ArrayType(FloatType())) == TupleType(FloatType())
    assert TupleType(IntType(), FloatType()) == TupleType(IntType(), FloatType())


def test_is_subtype_of_dsl_type(setup):
    """Tests if infinite subtyping is working correctly."""
    assert TupleType().is_subtype_of(DSLType())
    assert BoolType().is_subtype_of(DSLType())
    assert FloatType().is_subtype_of(DSLType())
    assert FloatType().is_subtype_of(FloatType())
    assert not FloatType().is_subtype_of(IntType())
    assert ArrayType(IntType()).is_subtype_of(ArrayType(DSLType()))
    assert TupleType(IntType(), BoolType()).is_subtype_of(
        TupleType(DSLType(), DSLType())
    )
    assert ArrayType(TupleType(IntType(), BoolType())).is_subtype_of(
        ArrayType(TupleType(DSLType(), DSLType()))
    )
