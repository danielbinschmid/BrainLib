from abc import ABC
from dataclasses import dataclass
from typing import List, Dict, Hashable, Any, Tuple, Iterable

from brainlib.dsl import DSLType
from brainlib.vsa import (
    VSAPlugin,
    InternalVectorRef,
    VSAPluginData,
    VSAPluginConfig,
    ConfigConflictError,
)
from .store import Store, PythonStore
from ...dsl import VectorType, TupleType


class GeneralStore(Store, ABC):
    """Represents a general store implementation."""

    def __init__(self, config: VSAPluginConfig):
        """Create a new GeneralStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """
        assert isinstance(config, GeneralStoreConfig)
        super().__init__(config, TupleType(VectorType(), config.value_type))


class PythonGeneralStore(GeneralStore, PythonStore[Tuple[InternalVectorRef, Any]]):
    """Represents a general store implementation in python."""

    data: Dict[InternalVectorRef, Any]
    """Data saved in store"""

    def __init__(self, config: VSAPluginConfig):
        """Create a new GeneralStore

        Creates a new Store with a predefined config

        Args:
            config: The VSAPluginConfig of this plugin
        """

        super().__init__(config)

    def get_key_vectors(self) -> Iterable[InternalVectorRef]:
        return self.data.keys()

    def handle_all_entries(self) -> List[Tuple[InternalVectorRef, Any]]:
        return [*self.data.items()]

    def handle_get_entry(self, key: InternalVectorRef) -> Tuple[InternalVectorRef, Any]:
        return key, self.data[key]

    def handle_set_entry(
        self, entry: Tuple[InternalVectorRef, Any]
    ) -> Tuple[InternalVectorRef, Any]:
        key, value = entry
        self.data[key] = value
        return entry

    def handle_remove_entry(
        self, key: InternalVectorRef
    ) -> Tuple[InternalVectorRef, Any]:
        return key, self.data.pop(key)

    def setstate(
        self, state: VSAPluginData, vector_refs: Dict[Hashable, InternalVectorRef]
    ) -> None:
        if self.config is not state.config:
            raise ConfigConflictError(
                "The config of this store does not match the config of data"
            )
        assert isinstance(state, GeneralStoreData)

        self.data = {
            key_vector: self._escape_external(value, vector_refs)
            for key_vector, value in state.data.items()
        }

    def getstate(self) -> VSAPluginData:
        return GeneralStoreData(
            config=self.config,
            data={
                self._escape_internal(key_vector): self._escape_internal(value)
                for key_vector, value in self.data.items()
            },
        )

    def get_vectors(self) -> List[InternalVectorRef]:
        vectors = list(self.data.keys())
        for value in self.data.values():
            self._find_vectors(value, vectors)
        return vectors

    def _escape_internal(self, data: Any) -> Any:
        """Escapes internal data

        Args:
            data: The data to escape

        Returns:
            The escaped data
        """

        if isinstance(data, Tuple):
            return tuple(self._escape_internal(tuple_element) for tuple_element in data)
        elif isinstance(data, List):
            return [self._escape_internal(list_element) for list_element in data]
        elif isinstance(data, InternalVectorRef):
            return _VectorData(data.id)
        else:
            return data

    def _escape_external(
        self, data: Any, vector_refs: Dict[Hashable, InternalVectorRef]
    ) -> Any:
        """Escapes external data

        Args:
            data: The data to escape
            vector_refs: Lookup for InternalVectorRefs

        Returns:
            The escaped data
        """

        if isinstance(data, Tuple):
            return tuple(
                self._escape_external(tuple_element, vector_refs)
                for tuple_element in data
            )
        elif isinstance(data, List):
            return [
                self._escape_external(list_element, vector_refs)
                for list_element in data
            ]
        elif isinstance(data, _VectorData):
            return vector_refs[data.id]
        else:
            return data

    def _find_vectors(self, data: Any, vectors: List[InternalVectorRef]) -> None:
        """Collects all InternalVectorRefs in data and adds them to vectors

        Args:
            data: The data object to search for InternalVectorRefs
            vectors: the list of InternalVectorRefs
        """

        if isinstance(data, Tuple) or isinstance(data, List):
            for data_item in data:
                self._find_vectors(data_item, vectors)
        elif isinstance(data, InternalVectorRef):
            vectors.append(data)


class GeneralStoreConfig(VSAPluginConfig):
    """Config for a general store"""

    value_type: DSLType
    """Type of value elements"""

    def __init__(self, value_type: DSLType):
        """Creates a new GeneralStoreConfig

        Args:
            value_type: The type for values
        """
        super().__init__("GeneralStore")
        self.value_type = value_type


@dataclass
class GeneralStoreData(VSAPluginData):
    """Data for a general store"""

    data: Dict[Hashable, Any]
    """Data stored in the store"""


@dataclass
class _VectorData:
    """Vector representation used during serialization"""

    id: Hashable
    """Id of the vector"""
