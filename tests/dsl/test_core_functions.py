import numpy
from numpy.testing import assert_almost_equal
import pytest
from math import pi
from brainlib.dsl import *
from brainlib.dsl.core_functions import SingularTypeError
from brainlib.dsl.dsl_function import IncompatibleCompositionError
from brainlib.vsa.mapi import MAPINumpy, MAPI, MAPIConfig


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [mapi.implementations[0], mapi]


def test_ident_function(setup):
    """Tests if multiple ident functions are working in a chain."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Permutate().with_input(UVectorType())
        >> Ident()
        >> Permutate()
        >> Ident()
        >> Permutate()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function(vector_ref)
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_ident_with_input(setup):
    """Tests DSLFunctionDef header for DSLType."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_index_operator_incompatible(setup):
    """Tests if unnecessary use of index operator raises an exception a expected."""
    mapi_numpy, mapi = setup
    with pytest.raises(SingularTypeError):
        mapi.compile(Bundle().with_input(ArrayType(UVectorType()))[0] >> Permutate())
    with pytest.raises(SingularTypeError):
        mapi.compile(Bind().with_input(ArrayType(UVectorType()))[0] >> Permutate())
    with pytest.raises(SingularTypeError):
        mapi.compile(Permutate().with_input(UVectorType())[0] >> Permutate())
    with pytest.raises(ValueError):
        Ident().with_input(ArrayType(UVectorType()))[0]


def test_index_operator(setup):
    """Tests index operator usage with DSLFunctionDef header."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(UVectorType(), UVectorType()))[
        0
    ]
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_operator(setup):
    """Tests if index operator chaining works properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(
        TupleType(TupleType(UVectorType(), UVectorType()), UVectorType())
    )[0][0]
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(
        ((numpy.array([1, 2, 3]), numpy.array([3, 2, 1])), numpy.array([5, 6, 7]))
    )
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_index_operator_after_pipe_operator(setup):
    """Tests if the header DSLType is propagated correctly."""
    mapi_numpy, mapi = setup
    test = Ident()[0][0]
    example_dsl_operation = (
        Ident().with_input(TupleType(UVectorType(), UVectorType())) >> Ident()[0]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]), numpy.array([1, 2, 3])))
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_repeated_index_piping(setup):
    """Tests if repeated index piping works as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(
            TupleType(TupleType(UVectorType(), UVectorType()), UVectorType())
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
    example_dsl_operation = ComposeTuple(Ident().with_input(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_compose_tuple_invalid_composition():
    """Tests if invalid composition is recognized."""
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(TupleType(UVectorType(), UVectorType())) >> ComposeTuple(
            inner_dsl_function_defs=[Permutate()]
        )
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(IntType()) >> ComposeTuple(inner_dsl_function_defs=[Bind()])


def test_piped_compose_tuple_for_initial_type(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(UVectorType()) >> ComposeTuple()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_indexed_value(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(UVectorType())) >> Ident()[0] >> ComposeTuple()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_initial_type_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(UVectorType()) >> ComposeTuple(
        inner_dsl_function_defs=[Ident()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_tuple_for_initial_type_and_indexed_value_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(
        TupleType(UVectorType())
    ) >> ComposeTuple(inner_dsl_function_defs=[Ident()[0]])
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, tuple)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_compose_tuple_out_of_ident(setup):
    """Tests if the composition of tuple indices works properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(UVectorType())) >> Ident()[0] >> ComposeTuple()
    )
    example_dsl_operation2 = Ident().with_input(
        TupleType(UVectorType())
    ) >> ComposeTuple(inner_dsl_function_defs=[Ident()[0]])
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    # TODO: Complete test.
    # assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_compose_tuple_sin_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(FloatType()) >> ComposeTuple(
        inner_dsl_function_defs=[Sin(Ident())]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.0), 0.0)


def test_compose_tuple_sin_cos_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(FloatType()) >> ComposeTuple(
        inner_dsl_function_defs=[Sin(), Cos()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(pi)[0], 0.0)
    assert_almost_equal(dsl_function(pi)[1], -1.0)


def test_compose_tuple_sin_tuple_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(FloatType())) >> ComposeTuple(
        inner_dsl_function_defs=[Sin(Ident()[0])]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((pi,))[0], 0.0)


def test_compose_tuple_sin_cos_tuple_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(FloatType())) >> ComposeTuple(
        inner_dsl_function_defs=[Sin(Ident()[0]), Cos(Ident()[0])]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((0.0,))
    assert_almost_equal(result[0], 0.0)
    assert_almost_equal(result[1], 1.0)


def test_compose_array_for_initial_type(setup):
    """Tests if wrapping a simple type with a tuple works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = ComposeArray(Ident().with_input(UVectorType()))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, list)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_compose_array_invalid_composition():
    """Tests if invalid composition is recognized."""
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(TupleType(UVectorType(), UVectorType())) >> ComposeArray(
            inner_dsl_function_defs=[Permutate()]
        )
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(IntType()) >> ComposeArray(inner_dsl_function_defs=[Bind()])

    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(IntType()) >> ComposeArray(
            inner_dsl_function_defs=[Ident(), Const(True)]
        )


def test_piped_compose_array_for_indexed_value(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(UVectorType())) >> Ident()[0] >> ComposeArray()
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, list)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_array_for_initial_type_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(UVectorType()) >> ComposeArray(
        inner_dsl_function_defs=[Ident()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(numpy.array([1, 2, 3]))
    assert isinstance(result, list)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_piped_compose_array_for_initial_type_and_indexed_value_with_traversion(setup):
    """Tests if wrapping a simple type with a tuple while piping this type works."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(
        TupleType(UVectorType())
    ) >> ComposeArray(inner_dsl_function_defs=[Ident()[0]])
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert isinstance(result, list)
    assert not (numpy.array([1, 2, 3]) - result[0]).any()


def test_compose_array_out_of_ident(setup):
    """Tests if the composition of tuple indices works properly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(UVectorType())) >> Ident()[0] >> ComposeArray()
    )
    example_dsl_operation2 = Ident().with_input(
        TupleType(UVectorType())
    ) >> ComposeArray(inner_dsl_function_defs=[Ident()[0]])
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((numpy.array([1, 2, 3]),))
    assert not (numpy.array([1, 2, 3]) - result[0]).any()
    # TODO: Complete test.
    # assert not (numpy.array([1, 2, 3]) - result[1]).any()


def test_compose_array_sin_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(FloatType()) >> ComposeArray(
        inner_dsl_function_defs=[Sin(Ident())]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(0.0), 0.0)


def test_compose_array_sin_cos_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(FloatType()) >> ComposeArray(
        inner_dsl_function_defs=[Sin(), Cos()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function(pi)[0], 0.0)
    assert_almost_equal(dsl_function(pi)[1], -1.0)


def test_compose_array_sin_tuple_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(FloatType())) >> ComposeArray(
        inner_dsl_function_defs=[Sin(Ident()[0])]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert_almost_equal(dsl_function((pi,))[0], 0.0)


def test_compose_array_sin_cos_tuple_example(setup):
    """Tests if operations in tuple compositions are possible."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(TupleType(FloatType())) >> ComposeArray(
        inner_dsl_function_defs=[Sin(Ident()[0]), Cos(Ident()[0])]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function((0.0,))
    assert_almost_equal(result[0], 0.0)
    assert_almost_equal(result[1], 1.0)


def test_const(setup):
    """Tests if constants can be used as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Const(5)
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(None) == 5
    example_dsl_operation = Const(numpy.array([1, 2, 3]))
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function(42)
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_python_function(setup):
    """Tests if a Python function can be called using the DSL."""
    mapi_numpy, mapi = setup
    example_dsl_operation = PythonFunction(
        lambda x: x * x, (IntType(), IntType())
    ).with_input(IntType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(5) == 25
    example_dsl_operation = PythonFunction(
        lambda x: sum(x), (UVectorType(), IntType())
    ).with_input(UVectorType())
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(numpy.array([1, 2, 3])) == 6


def test_perm_function(setup):
    """Tests if the permutation is created as expected."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Perm(permutation=[0]).with_input(TupleType(IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1,)) == 1
    example_dsl_operation = Perm(permutation=[0, 1, 2]).with_input(
        TupleType(IntType(), IntType(), IntType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2, 3)) == (1, 2, 3)
    example_dsl_operation = Perm(permutation=[0]).with_input(TupleType(IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1,)) == 1
    example_dsl_operation = Perm(permutation=[0, 1, 0]).with_input(
        TupleType(IntType(), IntType(), IntType())
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((1, 2, 3)) == (1, 2, 1)


def test_foreach_function(setup):
    """Tests correctness of foreach operation."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> Foreach(
        inner_dsl_function_defs=[Ident()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function([0, 1, 2]) == [0, 1, 2]
    example_dsl_operation = Ident().with_input(ArrayType(IntType())) >> Foreach(
        inner_dsl_function_defs=[
            PythonFunction(lambda x: x * x, (IntType(), IntType()))
        ]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function([0, 1, 2]) == [0, 1, 4]
    # TODO: Support the following.
    # example_dsl_operation = Foreach(Add(Ident(), Const(1))).with_input(ArrayType(IntType()))
    # dsl_function = mapi.compile(example_dsl_operation)
    # assert dsl_function([0, 1, 2]) == [1, 2, 3]


def test_if_function(setup):
    """Tests if a conditional is calculated correctly."""
    mapi_numpy, mapi = setup
    example_dsl_operation = If().with_input(TupleType(BoolType(), IntType(), IntType()))
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function((True, 1, 0)) == 1
    assert dsl_function((False, 1, 0)) == 0
    example_dsl_operation = Const((True, 1, 0)) >> If()
    dsl_function = mapi.compile(example_dsl_operation)
    assert dsl_function(True) == 1
    example_dsl_operation = Const((True, 1, 0)) >> If()
    dsl_function = mapi.compile(example_dsl_operation)


def test_seq_function(setup):
    """Tests sequence operation on vectors. The result of the first operation is carried over using a store."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(UVectorType())) >> Seq(
        inner_dsl_function_defs=[Perm(Bind()), Bundle()]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function((vector_ref_1, vector_ref_2))
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 6, 12]) - result).any()
    example_dsl_operation = Ident().with_input(ArrayType(UVectorType())) >> Seq(
        inner_dsl_function_defs=[
            Perm(Permutate(Bundle())),
            Perm(Permutate(Bundle())),
            Perm(Bundle()),
            Bind(),
        ]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function((vector_ref_1, vector_ref_2))
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([8, 18, 21]) - result).any()


def test_seq_function_with_new_vector(setup):
    """Tests sequence operation on vectors. A new vector is created for the result."""
    mapi_numpy, mapi = setup
    example_dsl_operation = Ident().with_input(ArrayType(UVectorType())) >> Seq(
        inner_dsl_function_defs=[Perm(Bind(new_vector=True)), Bundle(new_vector=True)]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function((vector_ref_1, vector_ref_2))
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([2, 4, 6]) - result).any()
    example_dsl_operation = Ident().with_input(ArrayType(UVectorType())) >> Seq(
        inner_dsl_function_defs=[
            Perm(Permutate(Bundle(new_vector=True))),
            Perm(Permutate(Bundle(new_vector=True))),
            Perm(Bundle(new_vector=True)),
            Bind(new_vector=True),
        ]
    )
    dsl_function = mapi.compile(example_dsl_operation)
    vector_ref_1 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    vector_ref_2 = mapi.import_unnormalized_vector(numpy.array([1, 2, 3]))
    result_vector_ref = dsl_function((vector_ref_1, vector_ref_2))
    (result, _) = mapi.export_vector(result_vector_ref)
    assert not (numpy.array([1, 4, 9]) - result).any()


def test_seq_function_invalid_composition():
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(TupleType(UVectorType(), UVectorType())) >> Seq(
            inner_dsl_function_defs=[Permutate()]
        )
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(IntType()) >> Seq(inner_dsl_function_defs=[Bind()])
    with pytest.raises(IncompatibleCompositionError):
        Ident().with_input(IntType()) >> Seq(inner_dsl_function_defs=[Sqrt(), Sqrt()])
