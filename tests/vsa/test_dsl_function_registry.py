from typing import Optional, List
from brainlib.dsl import *
from brainlib.dsl.core_functions import InnerDSLFunctionNotSupportedError
from brainlib.vsa import (
    DSLCoreFunctionRegistry,
    DSLFunctionRegistry,
    MAPINumpy,
    MAPIConfig,
    MAPI,
)
from brainlib.vsa.dsl_function_registry import (
    _ImplementationElement,
    _MissingImplementationElement,
)
import numpy
import pytest


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpy(mapi_config)]
    mapi = MAPI(implementations)
    return [
        mapi.dsl_function_registry.dsl_core_function_registry,
        mapi.dsl_function_registry,
    ]


def test_dsl_function_registry_supports_function(setup):
    """Checks for initial DSLFunctionRegistry and DSLCoreFunctionRegistry support."""
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Bind() >> Permutate()
    assert dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert dsl_function_registry.supports_function(example_dsl_operation)


def test_dsl_function_registry_does_not_support_function(setup):
    """Checks for unavailable initial DSLFunctionRegistry and DSLCoreFunctionRegistry support.

    Behaviour:
        DSLCoreFunctionDef and its child objects are always supported, due to their implicit compile.
        Other DSLCoreFunction except DSLCoreFunctionDef and its child objects are only supported,
        if supported by an implementation. This is tested.
    """
    dsl_core_function_registry, dsl_function_registry = setup

    class NewDSLFunctionDef(Const):
        pass

    example_dsl_operation = Const() >> Ident() >> Perm() >> NewDSLFunctionDef()
    assert not dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert dsl_function_registry.supports_function(example_dsl_operation)

    class NewDSLFunctionDef(Bundle):
        pass

    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType())) >> NewDSLFunctionDef()
    )
    assert not dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert not dsl_function_registry.supports_function(example_dsl_operation)


def test_dsl_function_registry_recusive_support_check(setup):
    """Tests if a recursive support check is working as expected."""
    dsl_core_function_registry, dsl_function_registry = setup

    class NewDSLFunctionDef(Permutate):
        pass

    example_dsl_operation = Ident().with_input(VectorType()) >> ComposeTuple(
        inner_dsl_function_defs=[
            ComposeTuple(inner_dsl_function_defs=[NewDSLFunctionDef()])
        ]
    )
    assert not dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert not dsl_function_registry.supports_function(example_dsl_operation)

    example_dsl_operation = Ident().with_input(VectorType()) >> ComposeTuple(
        inner_dsl_function_defs=[ComposeTuple(inner_dsl_function_defs=[Perm()])]
    )
    assert not dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert dsl_function_registry.supports_function(example_dsl_operation)


def test_dsl_function_registry_compile_function(setup):
    """Tests if initial fallback compilation works properly."""
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm()
    dsl_function = dsl_function_registry.compile(example_dsl_operation)


class LowerSupportMAPINumpy(MAPINumpy):
    """MAPINumpy with reduced compatibility."""

    def __init__(self, supported_atomic_dsl_function_def_types):
        self.supported_atomic_dsl_function_def_types_attribute = (
            supported_atomic_dsl_function_def_types
        )
        super().__init__(MAPIConfig())

    @property
    def supported_atomic_dsl_function_def_types(self):
        return self.supported_atomic_dsl_function_def_types_attribute


def test_dsl_function_supports_distributed_function():
    """Tests if fallback compilation still works after lowering MAPINumpy support."""
    implementations = [
        LowerSupportMAPINumpy([Const]),
        LowerSupportMAPINumpy([Ident]),
        LowerSupportMAPINumpy([Perm]),
    ]
    mapi = MAPI(implementations)
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert mapi.dsl_function_registry.supports_function_without_core_function_registry(
        example_dsl_operation
    )
    assert mapi.dsl_function_registry.supports_function(example_dsl_operation)


def test_dsl_function_does_not_support_distributed_function():
    """Checks for correct support incompatibility without DSLCoreFunctionRegistry."""
    implementations = [LowerSupportMAPINumpy([Const]), LowerSupportMAPINumpy([Perm])]
    mapi = MAPI(implementations)
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert (
        not mapi.dsl_function_registry.supports_function_without_core_function_registry(
            example_dsl_operation
        )
    )
    assert mapi.dsl_function_registry.supports_function(example_dsl_operation)


def test_dsl_function_registry_ident_in_core_function_registry():
    """Ident fallback compilation example using LowerSupportMAPINumpy."""
    mapi_numpy = MAPINumpy(MAPIConfig())
    supported_atomic_dsl_function_def_types = (
        mapi_numpy.supported_atomic_dsl_function_def_types
    )
    implementations = [
        LowerSupportMAPINumpy(supported_atomic_dsl_function_def_types),
    ]
    mapi = MAPI(implementations)
    example_dsl_operation = Ident().with_input(VectorType()) >> Ident()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result).any()


def test_cut_dsl_function_def_depth(setup):
    """Tests DSLFunctionDef cut mechanics for correctness."""
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Ident() >> Perm()
    (
        outer_dsl_function_def,
        inner_dsl_function_def,
    ) = example_dsl_operation.cut_dsl_function_def(0)
    print(inner_dsl_function_def.composition_to_list())
    assert len(inner_dsl_function_def.composition_to_list()) == 2
    assert outer_dsl_function_def is None
    example_dsl_operation = Ident() >> Perm()
    (
        outer_dsl_function_def,
        inner_dsl_function_def,
    ) = example_dsl_operation.cut_dsl_function_def(1)
    assert len(inner_dsl_function_def.composition_to_list()) == 1
    assert isinstance(inner_dsl_function_def, Ident)
    assert len(outer_dsl_function_def.composition_to_list()) == 1
    assert isinstance(outer_dsl_function_def, Perm)
    example_dsl_operation = Ident() >> Perm()
    (
        outer_dsl_function_def,
        inner_dsl_function_def,
    ) = example_dsl_operation.cut_dsl_function_def(2)
    assert len(outer_dsl_function_def.composition_to_list()) == 2
    assert inner_dsl_function_def is None


def test_reduce_dsl_function_def_partition(setup):
    """Tests correctness of DSLFunctionRegistry partition reduction."""
    dsl_core_function_registry, dsl_function_registry = setup
    implementation_elements = [
        _ImplementationElement(lambda x: True, lambda x: x),
        _ImplementationElement(lambda x: True, lambda x: x),
    ]
    dsl_function_def_partition = [
        (Ident(), implementation_elements[0]),
        (Ident(), implementation_elements[0]),
    ]
    reduced_dsl_function_def_partition = (
        dsl_function_registry.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
    )
    assert len(reduced_dsl_function_def_partition) == 1
    composition = reduced_dsl_function_def_partition[0][0].composition_to_list()
    assert type(composition[0]) == Ident
    assert type(composition[1]) == Ident
    dsl_function_def_partition = [
        (Ident(), implementation_elements[0]),
        (Ident(), implementation_elements[1]),
    ]
    reduced_dsl_function_def_partition = (
        dsl_function_registry.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
    )
    assert len(reduced_dsl_function_def_partition) == 2
    composition = reduced_dsl_function_def_partition[0][0].composition_to_list()
    assert len(composition) == 1


def test_reduce_dsl_function_def_partition_edge_cases(setup):
    """Tests correctness edge cases of DSLFunctionRegistry partition reduction."""
    dsl_core_function_registry, dsl_function_registry = setup
    implementation_elements = [
        _ImplementationElement(lambda x: True, lambda x: x),
        _ImplementationElement(lambda x: True, lambda x: x),
    ]
    dsl_function_def_partition = [
        (Ident(), _MissingImplementationElement()),
        (Ident(), _MissingImplementationElement()),
    ]
    reduced_dsl_function_def_partition = (
        dsl_function_registry.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
    )
    assert len(reduced_dsl_function_def_partition) == 2
    composition = reduced_dsl_function_def_partition[0][0].composition_to_list()
    assert len(composition) == 1
    dsl_function_def_partition = [
        (Ident(), _MissingImplementationElement()),
        (Ident(), _MissingImplementationElement()),
        (Ident(), implementation_elements[0]),
    ]
    reduced_dsl_function_def_partition = (
        dsl_function_registry.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
    )
    assert len(reduced_dsl_function_def_partition) == 3
    composition = reduced_dsl_function_def_partition[0][0].composition_to_list()
    assert len(composition) == 1


def test_reduce_dsl_function_def_partition_alternating_implementation(setup):
    """Tests DSLFunctionRegistry partition reduction correctness for alternating fallbacks."""
    dsl_core_function_registry, dsl_function_registry = setup
    implementation_elements = [
        _ImplementationElement(lambda x: True, lambda x: x),
        _ImplementationElement(lambda x: True, lambda x: x),
    ]
    dsl_function_def_partition = [
        (Ident(), implementation_elements[0]),
        (Ident(), implementation_elements[1]),
        (Ident(), implementation_elements[0]),
        (Ident(), implementation_elements[1]),
        (Ident(), implementation_elements[0]),
    ]
    reduced_dsl_function_def_partition = (
        dsl_function_registry.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
    )
    assert len(reduced_dsl_function_def_partition) == 5
    composition = reduced_dsl_function_def_partition[0][0].composition_to_list()
    assert len(composition) == 1


def test_core_function_registry_fallbacks():
    """Tests registered fallbacks in DSLCoreFunctionDef."""
    mapi_numpy = MAPINumpy(MAPIConfig())
    mapi = MAPI([mapi_numpy])

    def compilation_function(
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is not None:
            raise InnerDSLFunctionNotSupportedError()
        return dsl_function

    mapi.dsl_function_registry.dsl_core_function_registry.register(
        Ident, lambda x: True, compilation_function
    )
    example_dsl_operation = Ident().with_input(VectorType()) >> Ident()
    dsl_function = mapi.compile(example_dsl_operation)
    result = dsl_function([numpy.array([1, 2, 3]), numpy.array([1, 2, 3])])
    assert not (numpy.array([1, 2, 3]) - result).any()
