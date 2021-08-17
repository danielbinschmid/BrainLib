from brainlib.dsl import *
from brainlib.vsa import (
    DSLCoreFunctionRegistry,
    DSLFunctionRegistry,
    MAPINumpy,
    MAPINumpyDef,
    MAPIConfig,
    MAPI,
)
import pytest


@pytest.fixture
def setup():
    mapi_config = MAPIConfig()
    implementations = [MAPINumpyDef().create_implementation(mapi_config)]
    mapi = MAPI(implementations)
    return [
        mapi.dsl_function_registry.dsl_core_function_registry,
        mapi.dsl_function_registry,
    ]


def test_dsl_function_registry_supports_function(setup):
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert dsl_function_registry.supports_function(example_dsl_operation)
    assert dsl_function_registry.hierarchy_supports_function(example_dsl_operation)


def test_dsl_function_registry_does_not_support_function(setup):
    class NewDSLFunctionDef(Const):
        pass

    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm() >> NewDSLFunctionDef()
    assert not dsl_function_registry.supports_function(example_dsl_operation)
    assert dsl_function_registry.hierarchy_supports_function(example_dsl_operation)

    class NewDSLFunctionDef(Bundle):
        pass

    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = (
        Ident().with_input(TupleType(VectorType())) >> NewDSLFunctionDef()
    )
    assert not dsl_function_registry.supports_function(example_dsl_operation)
    assert not dsl_function_registry.hierarchy_supports_function(example_dsl_operation)


def test_dsl_function_registry_compile_function(setup):
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm()
    dsl_function = dsl_function_registry.compile(example_dsl_operation)


class LowerSupportMAPINumpy(MAPINumpy):
    """MAPINumpy with reduced compatibility."""

    def __init__(self, supported_atomic_dsl_function_def_types):
        self.supported_atomic_dsl_function_def_types_attribute = (
            supported_atomic_dsl_function_def_types
        )

    @property
    def supported_atomic_dsl_function_def_types(self):
        return self.supported_atomic_dsl_function_def_types_attribute


def test_dsl_function_supports_distributed_function():
    implementations = [
        LowerSupportMAPINumpy([Const]),
        LowerSupportMAPINumpy([Ident]),
        LowerSupportMAPINumpy([Perm]),
    ]
    mapi = MAPI(implementations)
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert mapi.dsl_function_registry.supports_function(example_dsl_operation)
    assert mapi.dsl_function_registry.hierarchy_supports_function(example_dsl_operation)


def test_dsl_function_does_not_support_distributed_function():
    implementations = [LowerSupportMAPINumpy([Const]), LowerSupportMAPINumpy([Perm])]
    mapi = MAPI(implementations)
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert not mapi.dsl_function_registry.supports_function(example_dsl_operation)
    assert mapi.dsl_function_registry.hierarchy_supports_function(example_dsl_operation)
