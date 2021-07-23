from __future__ import annotations
import abc
from typing import Optional, List, Dict
from .property import InputProperty, OutputProperty, Property
from .connection import Connection
from typing import TypeVar, Generic

T = TypeVar("T", InputProperty, OutputProperty)


class Adapter(Generic[T]):
    """Interface for input- and output adapter.

    Class in between of Nodes and Connections. Consists of Properties, which can be connected to Properties of
    a counterpart Adapter via the Connection class. The variables of the properties can be directly accessed via
    a variable class property.
    """

    connections: List[Connection]
    """All the Connection instances which are interconnected with the Adapter."""
    node: Node
    """The corresponding Node."""
    properties: List[T]
    """Defines the properties of the adapter."""

    def __init__(self, properties: List[T]):
        """Creates a new Adapter instance.

        Args:
            node: Corresponding node.
            properties: Properties of which the Adapter consists of."""
        self.connections = []
        self.properties = properties


class InputAdapter(Adapter[InputProperty]):
    """Defines one input appendage of a Node.

    Consists of InputProperties, which can be connected to OutputProperties of
    an according OutputAdapter.
    """

    def __init__(self, properties: List[InputProperty]):
        """Creates a new OutputAdapter instance.

        Args:
            properties: Output property elements of the adapter
        """
        if len(properties) == 0:
            raise ValueError(
                "Can not instantiate InputAdapter without input properties"
            )
        for property in properties:
            property.adapter = self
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
        """
        if len(properties) == 0:
            raise ValueError(
                "Can not instantiate InputAdapter without input properties"
            )
        for property in properties:
            property.adapter = self
        super().__init__(properties)

        self.case = case

    @property
    def cases(self) -> List[str]:
        """Returns all cases of the interconnected node."""
        if self.node is None:
            raise ReferenceError("Non-existing Node accessed.")
        else:
            return self.node.cases
