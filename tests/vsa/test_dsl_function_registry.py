from brainlib.dsl import *
from brainlib.vsa import (
    DSLCoreFunctionRegistry,
    DSLFunctionRegistry,
    ImplementationFlag,
)
import pytest


@pytest.fixture
def setup():
    dsl_core_function_registry = DSLCoreFunctionRegistry()
    dsl_function_registry = DSLFunctionRegistry(dsl_core_function_registry)
    dsl_function_registry.register(type(Ident()), lambda x: True, lambda x: x)
    dsl_function_registry.register(type(Perm()), lambda x: True, lambda x: x)
    dsl_function_registry.register(type(Const()), lambda x: True, lambda x: x)
    return [dsl_core_function_registry, dsl_function_registry]


def test_dsl_function_registry_register_function(setup):
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert dsl_function_registry.supports_function(example_dsl_operation)
    assert dsl_function_registry.hierarchy_supports_function(example_dsl_operation)


def test_yet_unimplemented_implementation_flag(setup):
    dsl_core_function_registry, dsl_function_registry = setup
    example_dsl_operation = Const() >> Ident() >> Perm()
    with pytest.raises(NotImplementedError):
        dsl_function_registry.compile(example_dsl_operation, ImplementationFlag.FORCE)
    with pytest.raises(NotImplementedError):
        dsl_function_registry.compile(
            example_dsl_operation, ImplementationFlag.OPTIMIZE_FOR
        )
