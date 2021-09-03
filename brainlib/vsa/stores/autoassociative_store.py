from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from typing import List, Dict, Set
from brainlib.vsa import (
    InternalVectorRef,
    VSAPlugin,
    VSAPluginConfig,
    VSAPluginData,
    ConfigConflictError,
)


class AutoassociativeStore(VSAPlugin):
    """Represents a autoassociative store implementation."""

    data: Set[InternalVectorRef]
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
