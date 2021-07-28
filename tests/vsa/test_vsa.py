from .vsa_mocks import *
from brainlib.vsa import VSAPluginRegistry, HasPluginsException, ConfigConflictException
import pytest


def test_create_with_data():
    """Tests creating a VSA with optional data"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    config = MockVSAConfig()
    vsa = MockVSA(registry, config, MockVSAData(config, [], "Test"))
    assert vsa.value == "Test"


def test_nested_serialization():
    """Tests that a VSA with some data and plugins is serialized correctly"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    registry.register_plugin(MockVSAPluginDef())

    vsa = MockVSA(registry, MockVSAConfig())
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
    """Tests that an Exception is raised if setstate is called if the VSA has plugins"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    registry.register_plugin(MockVSAPluginDef())

    vsa = MockVSA(registry, MockVSAConfig())
    plugin = vsa.create_plugin(MockVSAPluginConfig())

    with pytest.raises(HasPluginsException):
        vsa.__setstate__(vsa.__getstate__())


def test_setstate_wrong_config():
    """Tests that an Exception is raised if setstate is called with a conflicting config"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    vsa = MockVSA(registry, MockVSAConfig())

    with pytest.raises(ConfigConflictException):
        vsa.__setstate__(
            MockVSAData(config=MockVSAConfig(vsa_id="OtherVSA"), plugins=[], value="")
        )
