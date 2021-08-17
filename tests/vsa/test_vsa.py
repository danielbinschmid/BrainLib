from .vsa_mocks import *
from brainlib.vsa import DSLFunctionRegistry, HasPluginsError, ConfigConflictError
import pytest


def test_create_with_data():
    """Tests creating a VSA with optional data"""

    implementations = [
        MockVSAImplementationDef().create_implementation(MockVSAConfig())
    ]
    config = MockVSAConfig()
    dsl_function_registry = DSLFunctionRegistry()
    vsa = MockVSA(
        implementations, config, dsl_function_registry, MockVSAData(config, [], "Test")
    )
    assert vsa.value == "Test"


def test_nested_serialization():
    """Tests that a VSA with some data and plugins is serialized correctly"""

    implementations = [
        MockVSAImplementationDef().create_implementation(MockVSAConfig())
    ]
    config = MockVSAConfig()
    dsl_function_registry = DSLFunctionRegistry()
    vsa = MockVSA(implementations, config, dsl_function_registry)
    vsa.value = "TestVSA"
    plugin = vsa.create_plugin(MockVSAPluginConfig())
    plugin.value = "TestPlugin"

    data = vsa.__getstate__()

    new_vsa = MockVSA(registry, data.config, data)

    assert data.value == "TestVSA"
    assert len(data.plugins) == 1
    assert data.plugins[0].value == "TestPlugin"

    assert new_vsa.value == "TestVSA"
    assert len(new_vsa.plugins) == 1
    assert new_vsa.plugins[0].value == "TestPlugin"


def test_setstate_has_plugins():
    """Tests that an Error is raised if setstate is called if the VSA has plugins"""

    implementations = [
        MockVSAImplementationDef().create_implementation(MockVSAConfig())
    ]
    config = MockVSAConfig()
    dsl_function_registry = DSLFunctionRegistry()
    vsa = MockVSA(implementations, config, dsl_function_registry)
    plugin = vsa.create_plugin(MockVSAPluginConfig())

    with pytest.raises(HasPluginsError):
        vsa.__setstate__(vsa.__getstate__())


def test_setstate_wrong_config():
    """Tests that an Error is raised if setstate is called with a conflicting config"""

    implementations = [
        MockVSAImplementationDef().create_implementation(MockVSAConfig())
    ]
    config = MockVSAConfig()
    dsl_function_registry = DSLFunctionRegistry()
    vsa = MockVSA(implementations, config, dsl_function_registry)

    with pytest.raises(ConfigConflictError):
        vsa.__setstate__(
            MockVSAData(config=MockVSAConfig(vsa_id="OtherVSA"), plugins=[], value="")
        )
