from .vsa_mocks import *
from brainlib.vsa import (
    VSAPluginRegistry,
    NoSupportedImplementationException,
    ForcedImplementationNotHardwareSupportedException,
    ConfigNotForcedImplementationSupportedException,
    ImplementationExistsException,
)
import pytest


def test_use_most_efficient_implementation():
    """Test that if mulitple VSAImplementations are available, the most efficient one is used"""

    registry = VSAPluginRegistry()
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation1", efficiency=1)
    )
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation2", efficiency=5)
    )
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation3", efficiency=2)
    )

    vsa = MockVSA(registry, MockVSAConfig())
    assert vsa._implementation.implementation_def.implementation_id == "Implementation2"


def test_no_hardware_supported_implementation():
    """Test that an Exception is raised if no VSAImplementaiton is hardware supported"""

    registry = VSAPluginRegistry()
    registry.register_implementation(
        MockVSAImplementationDef(is_hardware_supported=False)
    )
    with pytest.raises(NoSupportedImplementationException):
        MockVSA(registry, MockVSAConfig())


def test_no_config_supported_implementation():
    """Test that an Exception is raised if no VSAImplementaiton is hardware supported"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef(supports_config=False))
    with pytest.raises(NoSupportedImplementationException):
        MockVSA(registry, MockVSAConfig())


def test_force_implementation():
    """Tests the force_implementation option of VSAConfig to force an implementation"""

    registry = VSAPluginRegistry()
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation1", efficiency=1)
    )
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation2", efficiency=5)
    )

    vsa = MockVSA(registry, MockVSAConfig(force_implementation="Implementation1"))
    assert vsa._implementation.implementation_def.implementation_id == "Implementation1"


def test_forced_implementation_is_not_hardware_supported():
    """Test that an Exception is raised because the forced implementation is not hardware supported"""

    registry = VSAPluginRegistry()
    registry.register_implementation(
        MockVSAImplementationDef(
            implementation_id="Implementation1", is_hardware_supported=False
        )
    )
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation2")
    )

    with pytest.raises(ForcedImplementationNotHardwareSupportedException):
        MockVSA(registry, MockVSAConfig(force_implementation="Implementation1"))


def test_forced_implementation_does_not_support_config():
    """Test that an Exception is raised because the forced implementation does not support the config"""

    registry = VSAPluginRegistry()
    registry.register_implementation(
        MockVSAImplementationDef(
            implementation_id="Implementation1", supports_config=False
        )
    )
    registry.register_implementation(
        MockVSAImplementationDef(implementation_id="Implementation2")
    )

    with pytest.raises(ConfigNotForcedImplementationSupportedException):
        MockVSA(registry, MockVSAConfig(force_implementation="Implementation1"))


def test_cannot_register_implementation_twice():
    """Tests that two implementations with the same identifier cannot be both registered"""

    registry = VSAPluginRegistry()
    registry.register_implementation(MockVSAImplementationDef())
    with pytest.raises(ImplementationExistsException):
        registry.register_implementation(MockVSAImplementationDef())
