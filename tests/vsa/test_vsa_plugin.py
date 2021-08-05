from .vsa_mocks import *
from brainlib.vsa import (
    VSAPluginRegistry,
    NoSupportedPluginImplementationException,
    NoSupportedPluginImplementationException,
    ConfigNotForcedPluginImplementationSupportedException,
    PluginImplementationExistsException,
)
import pytest


@pytest.fixture
def setup():
    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    vsa = MockVSA(registry)
    return [registry, vsa]


def test_use_most_efficient_implementation(setup):
    """Test that if mulitple VSAPlugin implementations are available, the most efficient one is used"""

    registry, vsa = setup
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation1", efficiency=1)
    )
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation2", efficiency=5)
    )
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation3", efficiency=2)
    )

    plugin = vsa.create_plugin(MockVSAPluginConfig())
    assert plugin.plugin_def.plugin_implementation_id == "Implementation2"


def test_no_hardware_supported_plugin(setup):
    """Test that an Exception is raised because no registered plugin is hardware supported"""

    registry, vsa = setup
    registry.register_plugin(MockVSAPluginDef(is_hardware_supported=False))
    with pytest.raises(NoSupportedPluginImplementationException):
        plugin = vsa.create_plugin(MockVSAPluginConfig())


def test_no_config_supported_plugin(setup):
    """Test that an Exception is raised because no registered plugin supports the provided config"""

    registry, vsa = setup
    registry.register_plugin(MockVSAPluginDef(supports_config=False))
    with pytest.raises(NoSupportedPluginImplementationException):
        plugin = vsa.create_plugin(MockVSAPluginConfig())


def test_create_with_data(setup):
    """Tests that providing the optional VSAPluginData actually initializes the VSAPlugin"""

    registry, vsa = setup
    registry.register_plugin(MockVSAPluginDef())
    config = MockVSAPluginConfig()
    plugin = vsa.create_plugin(
        config, MockVSAPluginData(config=config, value="TestValue")
    )
    assert plugin.value == "TestValue"


def test_force_implementation(setup):
    """Tests the force_implementation option of VSAPluginConfig to force an implementation"""

    registry, vsa = setup
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation1", efficiency=1)
    )
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation2", efficiency=5)
    )

    plugin = vsa.create_plugin(
        MockVSAPluginConfig(force_implementation="Implementation1")
    )
    assert plugin.plugin_def.plugin_implementation_id == "Implementation1"


def test_forced_plugin_is_not_hardware_supported(setup):
    """Test that an Exception is raised because the forced plugin is not hardware supported"""

    registry, vsa = setup
    registry.register_plugin(
        MockVSAPluginDef(
            plugin_implementation_id="Implementation1", is_hardware_supported=False
        )
    )
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation2")
    )
    with pytest.raises(ForcedPluginImplementationNotHardwareSupportedException):
        plugin = vsa.create_plugin(
            MockVSAPluginConfig(force_implementation="Implementation1")
        )


def test_forced_plugin_does_not_support_config(setup):
    """Test that an Exception is raised because the forced plugin does not support the config"""

    registry, vsa = setup
    registry.register_plugin(
        MockVSAPluginDef(
            plugin_implementation_id="Implementation1", supports_config=False
        )
    )
    registry.register_plugin(
        MockVSAPluginDef(plugin_implementation_id="Implementation2")
    )
    with pytest.raises(ConfigNotForcedPluginImplementationSupportedException):
        plugin = vsa.create_plugin(
            MockVSAPluginConfig(force_implementation="Implementation1")
        )


def test_cannot_register_plugin_twice():
    """Tests that two plugins with the same plugin_implementation_id cannot be both registered"""

    registry = VSAPluginRegistry()
    registry.register_plugin(MockVSAPluginDef())
    with pytest.raises(PluginImplementationExistsException):
        registry.register_plugin(MockVSAPluginDef())
