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
        super().__init__(implementations, config, data)

    def __setstate__(self, state: VSAData) -> None:
        super().__setstate__(state)
        assert isinstance(state, MockVSAData)
        self.value = state.value

    def __getstate__(self) -> MockVSAData:
        return MockVSAData(
            config=self.config,
            plugins=[plugin.__getstate__() for plugin in self.plugins],
            value=self.value,
        )


class MockVSAImplementation(VSAImplementation[List[int], List[int]]):
    """Mock VSAImplementation for testing"""

    def __init__(self, config: VSAConfig):
        super().__init__(config)

    def supports_function(self, function_def: DSLFunctionDef) -> bool:
        return True

    def supports_plugin(self, plugin_config: VSAPluginConfig) -> bool:
        return False

    def create_plugin(self, config: VSAPluginConfig) -> VSAPlugin:
        raise NotImplementedError()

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

    def __init__(self, config: VSAPluginConfig):
        super().__init__(config)

    def __setstate__(self, state: MockVSAPluginData) -> None:
        self.value = state.value

    def __getstate__(self) -> MockVSAPluginData:
        return MockVSAPluginData(config=self.config, value=self.value)
