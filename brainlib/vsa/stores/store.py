from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Tuple, Optional, Hashable
from collections import Iterable
from brainlib.dsl import DSLType, DSLFunctionDef, VoidType, ArrayType, VectorType
from brainlib.vsa import VSAPlugin, InternalVectorRef, VSAPluginConfig
from brainlib.vsa.vsa_plugin import VSAPluginImplementation

T = TypeVar("T")
"""Type of the plugin entry"""


class Store(VSAPlugin, ABC):
    """Abstract store"""

    _entry_type: DSLType
    """Type of an entry"""

    def __init__(self, id_: Hashable, config: VSAPluginConfig, entry_type: DSLType):
        """Create a new VSAPlugin

        Creates a new Store with a predefined config

        Args:
            id_: Id used for serialization
            config: The VSAPluginConfig of this plugin
            entry_type: The type of an entry
        """

        super().__init__(id_, config)
        self._entry_type = entry_type

    def all_entries(
        self, input_argument: Optional[DSLFunctionDef] = None
    ) -> DSLFunctionDef:
        """DSLFunctionDef which returns all entries of the store
        The returned DSLFunctionDef takes no input and returns a list of entries

        Args:
            input_argument: Function input argument. Usually passed from subclass.

        Returns:
            Created DSLFunctionDef
        """
        return AllEntries(self, self._entry_type, input_argument)

    def get_entry(
        self, input_argument: Optional[DSLFunctionDef] = None
    ) -> DSLFunctionDef:
        """DSLFunctionDef which gets an entry
        The returned DSLFunctionDef takes a key as input and returns the entry

        Args:
            input_argument: Function input argument. Usually passed from subclass.

        Returns:
            Created DSLFunctionDef
        """
        return GetEntry(self, self._entry_type, input_argument)

    def set_entry(
        self, input_argument: Optional[DSLFunctionDef] = None
    ) -> DSLFunctionDef:
        """DSLFunctionDef which sets an entry
        The returned DSLFunctionDef takes an entry as input, and returns the same entry

        Args:
            input_argument: Function input argument. Usually passed from subclass.

        Returns:
            Created DSLFunctionDef
        """
        return SetEntry(self, self._entry_type, input_argument)

    def remove_entry(
        self, input_argument: Optional[DSLFunctionDef] = None
    ) -> DSLFunctionDef:
        """DSLFunctionDef which removes an entry
        The created DSLFunctionDef takes a key as input and returns the removed entry

        Args:
            input_argument: Function input argument. Usually passed from subclass.

        Returns:
            Created DSLFunctionDef
        """
        return RemoveEntry(self, self._entry_type, input_argument)


class StoreImplementation(VSAPluginImplementation, ABC, Generic[T]):
    """Interface for python implementations of a store"""

    @abstractmethod
    def get_key_vectors(self) -> Iterable[InternalVectorRef]:
        """Gets all keys of the store"""

    @abstractmethod
    def handle_all_entries(self) -> List[T]:
        """Gets all entries

        Returns:
            All internal entries
        """

    @abstractmethod
    def handle_get_entry(self, key: InternalVectorRef) -> T:
        """Gets the entry associated with a key

        Args:
            key: the key of the value

        Returns:
            The entry associated with the key
        """

    @abstractmethod
    def handle_set_entry(self, entry: T) -> T:
        """Sets an entry

        Args:
            entry: The entry to set

        Returns
            The provided entry
        """

    @abstractmethod
    def handle_remove_entry(self, key: InternalVectorRef) -> T:
        """Removes an entry by key

        Args:
            key: the key of the entry to remove

        Returns:
            The removed entry
        """


class _StoreDSLFunctionDef(DSLFunctionDef):
    """DSLFunctionDef for store related methods"""

    store: Store
    """Associated store"""

    def __init__(
        self,
        store: Store,
        io_configurations: List[Tuple[DSLType, DSLType]],
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new _StoreDSLFunction

        Args:
            store: Associated store
            io_configurations: List of `io_configurations`.
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(io_configurations, input_argument, None)
        self.store = store


class AllEntries(_StoreDSLFunctionDef):
    """DSLFunctionDef to get all entries of a store"""

    def __init__(
        self,
        store: Store,
        entry_type: DSLType,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new AllEntries DSLFunctionDef

        Args:
            store: Associated store
            entry_type: The type of an entry
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(store, [(VoidType(), ArrayType(entry_type))], input_argument)


class GetEntry(_StoreDSLFunctionDef):
    """DSLFunctionDef to get all entries of a store"""

    def __init__(
        self,
        store: Store,
        entry_type: DSLType,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new GetEntry DSLFunctionDef

        Args:
            store: Associated store
            entry_type: The type of an entry
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(store, [(VectorType(), entry_type)], input_argument)


class SetEntry(_StoreDSLFunctionDef):
    """DSLFunctionDef to get all entries of a store. Returns the set entry"""

    def __init__(
        self,
        store: Store,
        entry_type: DSLType,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new SetEntry DSLFunctionDef

        Args:
            store: Associated store
            entry_type: The type of an entry
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(store, [(entry_type, entry_type)], input_argument)


class RemoveEntry(_StoreDSLFunctionDef):
    """DSLFunctionDef to get all entries of a store. Returns the removed entry"""

    def __init__(
        self,
        store: Store,
        entry_type: DSLType,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Creates a new RemoveEntry DSLFunctionDef

        Args:
            store: Associated store
            entry_type: The type of an entry
            input_argument: Function input argument. Usually passed from subclass.
        """
        super().__init__(store, [(VectorType(), entry_type)], input_argument)


class EntryDoesNotExistError(Exception):
    """Raised if an entry does not exist"""
