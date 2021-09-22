from .vsa_mocks import *
from brainlib.vsa import DSLFunctionRegistry, HasPluginsError, ConfigConflictError
import pytest


def test_create_with_data():
    """Tests creating a VSA with optional data"""

    implementations = [MockVSAImplementation(MockVSAConfig())]
    config = MockVSAConfig()
    vsa = MockVSA(
        implementations,
        config,
        MockVSAData(
            config,
            [],
            value="Test",
            vector_refs=[],
            vector_datas={},
            unnormalized_vector_datas={},
        ),
    )
    assert vsa.value == "Test"


def test_nested_serialization():
    """Tests that a VSA with some data and plugins is serialized correctly"""

    implementations = [MockVSAImplementation(MockVSAConfig())]
    config = MockVSAConfig()
    vsa = MockVSA(implementations, config)
    vsa.value = "TestVSA"
    plugin = vsa.create_plugin(MockVSAPluginConfig())
    plugin.value = "TestPlugin"

    data = vsa.getstate()

    new_implementations = [MockVSAImplementation(MockVSAConfig())]
    new_vsa = MockVSA(new_implementations, data.config, data)

    assert data.value == "TestVSA"
    assert len(data.plugins) == 1
    assert data.plugins[0].value == "TestPlugin"

    assert new_vsa.value == "TestVSA"
    assert len(new_vsa.plugins) == 1
    assert new_vsa.plugins[0].value == "TestPlugin"


def test_setstate_has_plugins():
    """Tests that an Error is raised if setstate is called if the VSA has plugins"""

    implementations = [MockVSAImplementation(MockVSAConfig())]
    config = MockVSAConfig()
    vsa = MockVSA(implementations, config)
    plugin = vsa.create_plugin(MockVSAPluginConfig())

    with pytest.raises(HasPluginsError):
        vsa.setstate(vsa.getstate())


def test_setstate_wrong_config():
    """Tests that an Error is raised if setstate is called with a conflicting config"""

    implementations = [MockVSAImplementation(MockVSAConfig())]
    config = MockVSAConfig()
    vsa = MockVSA(implementations, config)

    with pytest.raises(ConfigConflictError):
        vsa.setstate(
            MockVSAData(
                config=MockVSAConfig(vsa_id="OtherVSA"),
                plugins=[],
                value="",
                vector_refs=[],
                vector_datas={},
                unnormalized_vector_datas={},
            )
        )
