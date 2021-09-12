from abc import ABC
from dataclasses import dataclass
from typing import List, Dict, Hashable, Any, Tuple, Iterable

from brainlib.dsl import DSLType
from brainlib.vsa import (
    InternalVectorRef,
    VSAPluginData,
    VSAPluginConfig,
    ConfigConflictError,
    VSAPlugin,
)
from .store import Store, EntryDoesNotExistError, StoreImplementation
from ...dsl import VectorType, TupleType


class GeneralStore(Store, ABC):
    """Represents a general store implementation."""

    def __init__(self, id_: Hashable, config: VSAPluginConfig):
        """Create a new GeneralStore

        Creates a new Store with a predefined config

        Args:
            id_: Id used for serialization
            config: The VSAPluginConfig of this plugin
        """
        assert isinstance(config, GeneralStoreConfig)
        super().__init__(id_, config, TupleType(VectorType(), config.value_type))


class GeneralStoreImplementation(StoreImplementation[Tuple[InternalVectorRef, Any]]):
    """Represents a general store implementation in python."""

    data: Dict[InternalVectorRef, Any]
    """Data saved in store"""

    def __init__(self, id_: Hashable, config: VSAPluginConfig):
        super().__init__(id_, config)
        self.data = {}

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
        if key in self.data:
            self.handle_remove_entry(key)
        key.reference_counter += 1
        self._update_vector_reference_counter(value, 1)
        self.data[key] = value
        return entry

    def handle_remove_entry(
        self, key: InternalVectorRef
    ) -> Tuple[InternalVectorRef, Any]:
        if key in self.data:
            old_value = self.data.pop(key)
            self._update_vector_reference_counter(old_value, -1)
            key.reference_counter -= 1
            return key, old_value
        else:
            raise EntryDoesNotExistError()

    def setstate(
        self, state: VSAPluginData, vector_refs: Dict[Hashable, InternalVectorRef]
    ) -> None:
        if self.config is not state.config:
            raise ConfigConflictError(
                "The config of this store does not match the config of data"
            )
        assert isinstance(state, GeneralStoreData)

        for key_vector, value in state.data.items():
            self.handle_set_entry(
                (vector_refs[key_vector], self._escape_external(value, vector_refs))
            )

    def getstate(self) -> VSAPluginData:
        return GeneralStoreData(
            id=self.id,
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

    def _update_vector_reference_counter(
        self, data: Any, ref_counter_update: int
    ) -> None:
        """Adds ref_counter_update to the ref counter of all vectors in data

        Searches recursively for vectors

        Args:
            data: The data object to search for InternalVectorRefs
            ref_counter_update: The value added to all reference counters
        """

        if isinstance(data, Tuple) or isinstance(data, List):
            for data_item in data:
                self._update_vector_reference_counter(data_item, ref_counter_update)
        elif isinstance(data, InternalVectorRef):
            data.reference_counter += ref_counter_update

    def get_plugin(self) -> VSAPlugin:
        return GeneralStore(self.id, self.config)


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
