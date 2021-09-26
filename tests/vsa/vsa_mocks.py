from __future__ import annotations
from brainlib.vsa import (
    VSAImplementation,
    VSAConfig,
    VSAPlugin,
    VSA,
    VSAData,
    VSAPluginConfig,
    VSAPluginData,
    InternalVectorRef,
    VSAPluginImplementation,
)
from brainlib.dsl import DSLFunctionDef, DSLFunction
from typing import List, Optional, Dict, Any
from collections.abc import Hashable
from dataclasses import dataclass


class MockVSAConfig(VSAConfig):
    """Mock VSAConfig"""

    def __init__(
        self,
        vsa_id: Hashable = "MockVSA",
        vector_length: int = 1,
    ):
        super().__init__(vsa_id, vector_length)


@dataclass
class MockVSAData(VSAData):

    value: str = "Value"


class MockVSA(VSA[List[int], List[int]]):
    """Mock VSA for testing"""

    value: str = "Value"

    def __init__(
        self,
        implementations: List[VSAImplementation],
        config: VSAConfig = MockVSAConfig(),
        data: Optional[VSAData] = None,
    ):
        super().__init__(implementations, config, None, data)

    def setstate(self, state: VSAData) -> None:
        super().setstate(state)
        assert isinstance(state, MockVSAData)
        self.value = state.value

    def getstate(self) -> MockVSAData:
        super_state = super().getstate()
        return MockVSAData(
            config=super_state.config,
            plugins=super_state.plugins,
            vector_refs=super_state.vector_refs,
            vector_datas=super_state.vector_datas,
            unnormalized_vector_datas=super_state.unnormalized_vector_datas,
            value=self.value,
        )


class MockVSAImplementation(VSAImplementation[List[int], List[int]]):
    """Mock VSAImplementation for testing"""

    def __init__(self, config: VSAConfig):
        super().__init__(config)

    def supports_atomic_dsl_function_def(
        self, dsl_function_def: DSLFunctionDef
    ) -> bool:
        return False

    def supports_function(self, function_def: DSLFunctionDef) -> bool:
        return True

    def supports_plugin(self, plugin_config: VSAPluginConfig) -> bool:
        return True

    def create_plugin_internal(
        self, id_: Hashable, config: VSAPluginConfig
    ) -> VSAPlugin:
        return MockVSAPluginImplementation(id_, config)

    def export_vector(self, ref: InternalVectorRef) -> List[int]:
        raise NotImplementedError()

    def import_vector(self, vector: List[int]) -> InternalVectorRef:
        raise NotImplementedError()

    def import_unnormalized_vector(self, vector: List[int]) -> InternalVectorRef:
        raise NotImplementedError()

    def delete_vector(self, ref: InternalVectorRef) -> None:
        raise NotImplementedError()

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        raise NotImplementedError()

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()


@dataclass
class MockVSAPluginData(VSAPluginData):
    value: str = "Value"


class MockVSAPluginConfig(VSAPluginConfig):

    value: str = "Value"
    """A simple value used to test serialization"""

    def __init__(
        self,
        value: str = "value",
        plugin_id: Hashable = "MockVSAPlugin",
    ):
        super().__init__(plugin_id=plugin_id)
        self.value = value


class MockVSAPluginImplementation(VSAPluginImplementation):
    """Mock VSAPlugin with a simple value data"""

    value: str
    """A simple value used to test serialization"""

    def __init__(self, id_: Hashable, config: VSAPluginConfig):
        super().__init__(id_, config)
        assert isinstance(config, MockVSAPluginConfig)
        self.value = config.value

    def get_plugin(self) -> VSAPlugin:
        plugin = MockVSAPlugin(self.id, self.config)
        plugin.value = self.value
        return plugin

    def get_vectors(self) -> List[InternalVectorRef]:
        return []

    def setstate(self, state: MockVSAPluginData, _) -> None:
        self.value = state.value

    def getstate(self) -> MockVSAPluginData:
        return MockVSAPluginData(id=self.id, config=self.config, value=self.value)


class MockVSAPlugin(VSAPlugin):
    value: str = "Value"
    """A simple value used to test serialization"""
