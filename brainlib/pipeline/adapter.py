from __future__ import annotations
import abc
from typing import Optional, List
from .property import InputProperty, OutputProperty, Property
from typing import TypeVar, Generic

T = TypeVar("T", InputProperty, OutputProperty)


class Adapter(Generic[T]):
    """Interface for input- and output adapter.

    Class in between of Nodes and Connections. Consists of Properties, which can be connected to Properties of
    a counterpart Adapter via the Connection class. The variables of the properties can be directly accessed via
    a variable class property.
    """

    properties: List[T]
    """Defines the list of properties of the adapter."""

    def __init__(self, properties: List[T]):
        self.properties = properties


class InputAdapter(Adapter[InputProperty]):
    """Defines one input appendage of a Node.

    Consists of InputProperties, which can be connected to OutputProperties of
    an according OutputAdapter.
    """

    def __init__(self, properties: List[InputProperty]):
        """Creates a new OutputAdapter instance.

        Args:
            properties: The list of output property elements of the adapter
        """
        if len(properties) == 0:
            raise ValueError(
                "Can not instantiate InputAdapter without input properties"
            )
        super().__init__(properties)


class OutputAdapter(Adapter[OutputProperty]):
    """Defines one output appendage of a Node.

    Consists of OutputProperties, which can be connected to InputProperties of
    an according InputAdapter.
    """

    def __init__(self, properties: List[OutputProperty], case: Optional[str]):
        """Creates a new OutputAdapter instance.

        Args:
            properties: The list of output property elements of the adapter
            case: The output case and defaults to None, None suggests that no other output adapter exist for an
                according node.
        """
        if len(properties) == 0:
            raise ValueError(
                "Can not instantiate InputAdapter without input properties"
            )
        super().__init__(properties)
        self.case = case
