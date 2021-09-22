from __future__ import annotations

from typing import Optional, List, Dict
from .property import InputProperty, OutputProperty
from .connection import Connection
from .node import Node
from typing import TypeVar, Generic
from .positionable import Positionable
import uuid

T = TypeVar("T", InputProperty, OutputProperty)


class Adapter(Positionable, Generic[T]):
    """Interface for input- and output adapter.

    Class in between of Nodes and Connections. Consists of Properties, which can be connected to Properties of
    a counterpart Adapter via the Connection class. The variables of the properties can be directly accessed via
    a variable class property.
    """

    connections: List[Connection]
    """All the Connection instances which are interconnected with the Adapter."""
    node: Node
    """The corresponding Node."""
    properties: Dict[str, T]
    """Defines the properties of the adapter."""
    _id: Optional[str] = None
    """Optional id"""

    def __init__(self, properties: List[T]):
        """Creates a new Adapter instance.

        Args:
            properties: Properties of which the Adapter consists of."""
        self.connections = []
        self.properties = {prop.identifier: prop for prop in properties}

    @property
    def id(self) -> str:
        """Id of the adapter"""
        if self._id is None:
            self._id = uuid.uuid4().hex
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        """Setter for id"""
        self._id = value


class InputAdapter(Adapter[InputProperty]):
    """Defines one input appendage of a Node.

    Consists of InputProperties, which can be connected to OutputProperties of
    an according OutputAdapter.
    """

    def __init__(self, properties: List[InputProperty]):
        """Creates a new OutputAdapter instance.

        Args:
            properties: Output property elements of the adapter

        Raises:
            NoPropertiesException: if no properties are available.
        """
        if len(properties) == 0:
            raise NoPropertiesException(
                "Can not instantiate InputAdapter without input properties"
            )
        for prop in properties:
            prop.adapter = self
        super().__init__(properties)


class OutputAdapter(Adapter[OutputProperty]):
    """Defines one output appendage of a Node.

    Consists of OutputProperties, which can be connected to InputProperties of
    an according InputAdapter.
    """

    case: Optional[str]
    """The case of the output adapter."""

    def __init__(self, properties: List[OutputProperty], case: Optional[str]):
        """Creates a new OutputAdapter instance.

        Args:
            properties: Output property elements of the adapter
            case: The output case. Defaults to None, None suggests that no other output adapter exist for an
                according node.

        Raises:
            NoPropertiesException: if no properties are available.
        """
        if len(properties) == 0:
            raise NoPropertiesException(
                "Can not instantiate Output without output properties"
            )
        for prop in properties:
            prop.adapter = self
        super().__init__(properties)

        self.case = case

    @property
    def cases(self) -> List[str]:
        """Returns all cases of the interconnected node.

        Raises:
            AdapterNotAssignedToNodeException: If adapter is not assigned to a node."""
        if self.node is None:
            raise AdapterNotAssignedToNodeException("Non-existing Node accessed.")
        else:
            return self.node.cases


class AdapterNotAssignedToNodeException(Exception):
    """Raised if adapter is not assigned to a node"""


class NoPropertiesException(Exception):
    """Is used if a adapter is instantiated without properties"""
