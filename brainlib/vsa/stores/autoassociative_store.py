from __future__ import annotations

from abc import ABC
from collections.abc import Hashable
from dataclasses import dataclass
from typing import List, Dict, Set, Iterable
from brainlib.vsa import (
    InternalVectorRef,
    VSAPluginConfig,
    VSAPluginData,
    ConfigConflictError,
)
from .store import Store, PythonStore
from ...dsl import VectorType


class AutoassociativeStore(Store, ABC):
    """Represents a autoassociative store implementation."""

    def __init__(self, config: VSAPluginConfig):
        """Create a new AutoassociativeStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        super().__init__(config, VectorType())


class PythonAutoassociativeStore(AutoassociativeStore, PythonStore[InternalVectorRef]):
    """Represents a autoassociative store implementation with python."""

    data: Set[InternalVectorRef]
    """Data saved in store"""

    def __init__(self, config: VSAPluginConfig):
        """Create a new AutoassociativeStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        super().__init__(config)
        self.data = set()

    def get_key_vectors(self) -> Iterable[InternalVectorRef]:
        return self.data

    def handle_all_entries(self) -> List[InternalVectorRef]:
        return list(self.data)

    def handle_get_entry(self, key: InternalVectorRef) -> InternalVectorRef:
        return key

    def handle_set_entry(self, entry: InternalVectorRef) -> InternalVectorRef:
        self.data.add(entry)
        return entry

    def handle_remove_entry(self, key: InternalVectorRef) -> InternalVectorRef:
        self.data.remove(key)
        return key

    def setstate(
        self,
        state: VSAPluginData,
        vector_refs: Dict[Hashable, InternalVectorRef],
    ) -> None:
        if self.config is not state.config:
            raise ConfigConflictError(
                "The config of this store does not match the config of data"
            )
        assert isinstance(state, AutoassociativeStoreData)

        self.data = {vector_refs[vector] for vector in state.data}

    def getstate(self) -> VSAPluginData:
        return AutoassociativeStoreData(
            config=self.config,
            data={vector.id for vector in self.data},
        )

    def get_vectors(self) -> List[InternalVectorRef]:
        return list(self.data)


@dataclass
class AutoassociativeStoreConfig(VSAPluginConfig):
    """Config for a AutoassociativeStore"""

    def __init__(self):
        """Creates a new AutoassociativeStoreConfig"""
        super().__init__("AutoassociativeStore")


@dataclass
class AutoassociativeStoreData(VSAPluginData):
    """Data for a AutoassociativeStore"""

    data: Set[Hashable]
