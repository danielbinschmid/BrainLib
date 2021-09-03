from __future__ import annotations

from abc import ABC
from collections.abc import Hashable
from dataclasses import dataclass
from typing import List, Dict, Tuple, Iterable
from brainlib.vsa import (
    InternalVectorRef,
    VSAPluginConfig,
    VSAPluginData,
    ConfigConflictError,
)
from .store import Store, PythonStore
from ...dsl import VectorType, TupleType


class HeteroassociativeStore(Store, ABC):
    """Represents a heteroassociative store implementation."""

    def __init__(self, config: VSAPluginConfig):
        """Create a new HeteroassociativeStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        super().__init__(config, TupleType(VectorType(), VectorType()))


class PythonHeteroassociativeStore(
    HeteroassociativeStore, PythonStore[Tuple[InternalVectorRef, InternalVectorRef]]
):
    """Represents a heteroassociative store implementation in python."""

    data: Dict[InternalVectorRef, InternalVectorRef]
    """Data saved in store"""

    def __init__(self, config: VSAPluginConfig):
        """Create a new HeteroassociativeStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        super().__init__(config)

    def get_key_vectors(self) -> Iterable[InternalVectorRef]:
        return self.data.keys()

    def handle_all_entries(self) -> List[Tuple[InternalVectorRef, InternalVectorRef]]:
        return [*self.data.items()]

    def handle_get_entry(
        self, key: InternalVectorRef
    ) -> Tuple[InternalVectorRef, InternalVectorRef]:
        return key, self.data[key]

    def handle_set_entry(
        self, entry: Tuple[InternalVectorRef, InternalVectorRef]
    ) -> Tuple[InternalVectorRef, InternalVectorRef]:
        key, value = entry
        self.data[key] = value
        return entry

    def handle_remove_entry(
        self, key: InternalVectorRef
    ) -> Tuple[InternalVectorRef, InternalVectorRef]:
        return key, self.data.pop(key)

    def setstate(
        self,
        state: VSAPluginData,
        vector_refs: Dict[Hashable, InternalVectorRef],
    ) -> None:
        if self.config is not state.config:
            raise ConfigConflictError(
                "The config of this store does not match the config of data"
            )
        assert isinstance(state, HeteroassociativeStoreData)

        self.data = {
            vector_refs[key_vector]: vector_refs[value_vector]
            for key_vector, value_vector in state.data.items()
        }

    def getstate(self) -> VSAPluginData:
        return HeteroassociativeStoreData(
            config=self.config,
            data={
                key_vector.id: value_vector.id
                for key_vector, value_vector in self.data.items()
            },
        )

    def get_vectors(self) -> List[InternalVectorRef]:
        return [*self.data.keys(), *self.data.values()]


@dataclass
class HeteroassociativeStoreConfig(VSAPluginConfig):
    """Config for a HeteroassociativeStore"""

    def __init__(self):
        """Creates a new HeteroassociativeStoreConfig"""
        super().__init__("HeteroassociativeStore")


@dataclass
class HeteroassociativeStoreData(VSAPluginData):
    """Data for a HeteroassociativeStore"""

    data: Dict[Hashable, Hashable]
