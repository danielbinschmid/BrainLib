from __future__ import annotations
from .property import InputProperty, OutputProperty
from enum import Enum, auto


class ConnectionType(Enum):
    NO_SPLIT = "NoSplit"
    SPLIT = "Split"
    MERGE = "Merge"


class Connection:
    """Connection object.

    Connects an InputProperty with an OutputProperty.
    """

    input_property: InputProperty
    """One end of the Connection."""
    output_property: OutputProperty
    """The other end of the Connection."""
    connection_type: ConnectionType
    """The type of the connection."""

    def __init__(
        self,
        output_property: OutputProperty,
        input_property: InputProperty,
        connection_type: ConnectionType = ConnectionType.NO_SPLIT,
    ):
        """Creates a new Connection instance.

        Args:
            input_property: One end of the Connection, corresponds to an InputAdapter.
            output_property: The other end of the Connection, corresponds to an OutputAdapter.
            connection_type: The type of the Connection, if this connection splits, merges or does nothing
                with the input, defaults to nothing.
        """
        self.input_property = input_property
        self.output_property = output_property
        self.connection_type = connection_type
        input_property.adapter.connections.append(self)
        output_property.adapter.connections.append(self)
