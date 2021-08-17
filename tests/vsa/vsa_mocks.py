from __future__ import annotations
from brainlib.vsa import *
from brainlib.dsl import DSLFunctionDef, DSLFunction
from typing import List, Optional, Dict, Any
from collections.abc import Hashable
from dataclasses import dataclass


class MockVSAImplementationConfig(VSAImplementationConfig):
    """Mock VSAImplementationConfig"""

    def __init__(
        self,
        vsa_id: Hashable = "MockVSA",
        vector_length: int = 1,
    ):
        super().__init__(vsa_id, vector_length)

class MockVSAConfig(VSAConfig):
    """Mock VSAImplementationConfig"""

@dataclass
class MockVSAData(VSAData):

    value: str = "Value"


class MockVSA(VSA[List[int]]):
    """Mock VSA for testing"""

    value: str = "Value"

    def __init__(
        self,
        implementations: List[VSAImplementation],
        config: VSAConfig = MockVSAConfig(),
        dsl_function_registry: DSLFunctionRegistry = None,
        data: Optional[VSAData] = None,
    ):
        super().__init__(implementations, config, dsl_function_registry, data)

    def __setstate__(self, state: VSAData) -> None:
        super().__setstate__(state)
        self.value = state.value

    def __getstate__(self) -> MockVSAData:
        return MockVSAData(
            config=self.config,
            plugins=[plugin.__getstate__() for plugin in self.plugins],
            value=self.value,
        )


class MockVSAImplementation(VSAImplementation[List[int]]):
    """Mock VSAImplementation for testing"""

    implementation_def: MockVSAImplementationDef
    """ImplementationDef used to create this implementation"""

    def __init__(self, config: VSAConfig, implementation_def: MockVSAImplementationDef):
        super().__init__(config)
        self.implementation_def = implementation_def

    def supports_function(self, function_def: DSLFunctionDef) -> bool:
        return True

    def supports_plugin(self, plugin_def: VSAPluginDef) -> bool:
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        raise NotImplementedError()

    def export_vector(self, ref: VectorRef) -> List[int]:
        raise NotImplementedError()

    def import_vector(self, vector: List[int]) -> VectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: VectorRef) -> None:
        raise NotImplementedError()

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        raise NotImplementedError()

    def start_profiling(*profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling() -> Dict[Hashable, Any]:
        raise NotImplementedError()


class MockVSAImplementationDef(VSAImplementationDef):
    """Mock VSAImplementationDef for testing"""

    _is_hardware_supported: bool
    _supports_config: bool
    _efficiency: int

    def __init__(
        self,
        vsa_id: Hashable = "MockVSA",
        implementation_id: Hashable = "MockVSAImplementation",
        is_hardware_supported: bool = True,
        supports_config: bool = True,
        efficiency: int = 1,
    ):
        super().__init__(vsa_id, implementation_id)
        self._is_hardware_supported = is_hardware_supported
        self._supports_config = supports_config
        self._efficiency = efficiency

    def is_hardware_supported(self) -> bool:
        return self._is_hardware_supported

    def supports_config(self, vsa_config: VSAConfig) -> bool:
        return self._supports_config

    def calc_efficiency(self, vsa_config: VSAConfig) -> float:
        return self._efficiency

    def create_implementation(self, vsa_config: VSAConfig) -> VSAImplementation:
        return MockVSAImplementation(vsa_config, self)


@dataclass
class MockVSAPluginData(VSAPluginData):

    value: str = "Value"


class MockVSAPluginConfig(VSAPluginConfig):
    def __init__(
        self,
        plugin_id: Hashable = "MockVSAPlugin",
        force_implementation: Optional[Hashable] = None,
    ):
        super().__init__(plugin_id=plugin_id, force_implementation=force_implementation)


class MockVSAPlugin(VSAPlugin):
    """Mock VSAPlugin with a simple value data"""

    value: str = "Value"
    """A simple value used to test serialization"""
    plugin_def: MockVSAPluginDef
    """PluginDef used to create this plugin"""

    def __init__(self, config: VSAPluginConfig, plugin_def: MockVSAPluginDef):
        super().__init__(config)
        self.plugin_def = plugin_def

    def __setstate__(self, state: MockVSAPluginData) -> None:
        self.value = state.value

    def __getstate__(self) -> MockVSAPluginData:
        return MockVSAPluginData(config=self.config, value=self.value)


class MockVSAPluginDef(VSAPluginDef):
    """Mock VSAPluginDef"""

    def __init__(
        self,
        plugin_id: Hashable = "MockVSAPlugin",
        plugin_implementation_id: Hashable = "MockPluginImplementation",
        is_hardware_supported: bool = True,
        supports_config: bool = True,
        efficiency: int = 1,
    ):
        super().__init__(plugin_id, plugin_implementation_id)
        self._is_hardware_supported = is_hardware_supported
        self._supports_config = supports_config
        self._efficiency = efficiency

    def is_hardware_supported(self) -> bool:
        return self._is_hardware_supported

    def supports_config(self, config: VSAPluginConfig) -> bool:
        return self._supports_config

    def calc_efficiency(self, config: VSAPluginConfig, vsa: VSA) -> float:
        return self._efficiency

    def create_plugin(self, config: VSAPluginConfig, vsa: VSA) -> VSAPlugin:
        return MockVSAPlugin(config, self)
