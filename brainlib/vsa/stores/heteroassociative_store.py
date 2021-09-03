from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from typing import List, Dict
from brainlib.vsa import (
    InternalVectorRef,
    VSAPlugin,
    VSAPluginConfig,
    VSAPluginData,
    ConfigConflictError,
)


class HeteroassociativeStore(VSAPlugin):
    """Represents a heteroassociative store implementation."""

    data: Dict[InternalVectorRef, InternalVectorRef]
    """Data saved in store"""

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
