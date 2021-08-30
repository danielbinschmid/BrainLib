from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from typing import List, Dict
from brainlib.vsa import InternalVectorRef, VSAPlugin, VSAPluginConfig, VSAPluginData


class HeteroassociativeStore(VSAPlugin):
    """Represents a heteroassociative store implementation."""

    vector_refs: Dict[Hashable, InternalVectorRef]

    def setstate(
        self,
        state: HeteroassociativeStoreData,
        vector_refs: Dict[Hashable, InternalVectorRef],
    ) -> None:
        self.config = state.config
        vector_refs = {
            id_: vector
            for id_, vector in vector_refs.items()
            if id_ in state.internal_vector_ref_ids
        }
        self.vector_refs = vector_refs

    def getstate(self) -> VSAPluginData:
        return HeteroassociativeStoreData(
            config=self.config, vector_refs=self.internal_vector_refs.keys()
        )

    def get_vectors(self) -> List[InternalVectorRef]:
        return self.internal_vector_refs.values()


class HeteroassociativeStoreConfig(VSAPluginConfig):
    pass


@dataclass
class HeteroassociativeStoreData(VSAPluginData):

    internal_vector_ref_ids: List[Hashable]
