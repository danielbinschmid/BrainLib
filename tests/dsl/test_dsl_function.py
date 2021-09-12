import numpy
import pytest
from brainlib.dsl import *
from brainlib.vsa.mapi import MAPINumpy, MAPI, MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_dsl_composition_check():
    """Tests if incompatible DSLType headers raise an exception as expected."""
    Permutate(Permutate().with_input(UVectorType()))
    Permutate(Bundle().with_input(ArrayType(UVectorType())))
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
        ComposeTuple(UVectorType())
    with pytest.raises(Exception):
        ComposeArray(UVectorType())
    with pytest.raises(Exception):
        Bundle(TupleType(UVectorType(), UVectorType()))


def test_ident_function_composition_conversion(setup):
    """Tests if composition conversion works properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(UVectorType())
        >> Ident()
        >> Permutate()
        >> Ident()
        >> Permutate()
    )
    composition = example_dsl_operation.composition_to_list()
    example_dsl_operation = DSLFunctionDef.from_composition(composition)
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()
    composition = [Ident(), Ident()]
    example_dsl_operation = DSLFunctionDef.from_composition(composition)
    composition = example_dsl_operation.composition_to_list()
    assert type(composition[0]) == Ident
    assert type(composition[1]) == Ident


def test_dsl_function_composition_conversion_edge_cases(setup):
    """Tests if composition conversion works properly."""
    example_dsl_operation = DSLFunctionDef.from_composition(list())
    assert example_dsl_operation is None
    composition = Ident().composition_to_list()
    example_dsl_operation = DSLFunctionDef.from_composition(composition)
    assert type(example_dsl_operation) == Ident


def test_dsl_function_atomicity_conversion(setup):
    """Tests if the atomicity conversion works as expected."""
    example_dsl_operation = Ident() >> Ident()
    atomic_dsl_function_def = example_dsl_operation.to_atomic_dsl_function_def()
    assert atomic_dsl_function_def.input_argument is None


def test_dsl_function_composition_conversion_atomicity(setup):
    """Tests composition to list conversion for atomicity correctness."""
    example_dsl_operation = (
        Permutate().with_input(UVectorType())
        >> Ident()
        >> Permutate()
        >> Ident()
        >> Permutate()
    )
    composition = example_dsl_operation.composition_to_list()
    assert len(composition) == 8
    for atomic_dsl_function_def in composition:
        assert len(atomic_dsl_function_def.composition_to_list()) == 1


def test_composition_with_inner_dsl_function_defs_to_list(setup):
    """Tests if composition conversion with respect to inner DSLFunctionDef works as expected."""
    example_dsl_operation = ComposeTuple(
        inner_dsl_function_defs=[ComposeTuple(inner_dsl_function_defs=[Ident()])]
    ).with_input(UVectorType())
    dsl_function_defs = (
        example_dsl_operation.composition_with_inner_dsl_function_defs_to_list()
    )
    assert len(dsl_function_defs) == 3
    for dsl_function_def in dsl_function_defs:
        assert dsl_function_def.input_argument is None
    example_dsl_operation = Ident() >> ComposeTuple(
        inner_dsl_function_defs=[ComposeTuple(inner_dsl_function_defs=[Ident()])]
    ).with_input(UVectorType())
    dsl_function_defs = (
        example_dsl_operation.composition_with_inner_dsl_function_defs_to_list()
    )
    assert len(dsl_function_defs) == 4
    for dsl_function_def in dsl_function_defs:
        assert dsl_function_def.input_argument is None
