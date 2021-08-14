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
    return [dsl_core_function_registry, dsl_function_registry]


def test_dsl_function_registry_register_function(setup):
    dsl_core_function_registry, dsl_function_registry = setup
    dsl_function_registry.register(type(Ident()), lambda x: True, lambda x: x)
    dsl_function_registry.register(type(Perm()), lambda x: True, lambda x: x)
    dsl_function_registry.register(type(Const()), lambda x: True, lambda x: x)
    example_dsl_operation = Const() >> Ident() >> Perm()
    assert dsl_function_registry.supports_function(example_dsl_operation)
    assert dsl_function_registry.hierarchy_supports_function(example_dsl_operation)
