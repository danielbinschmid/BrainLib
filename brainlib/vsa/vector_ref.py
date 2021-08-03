from __future__ import annotations
from collections.abc import Hashable
from typing import Any


class VectorRef:
    """A reference encapsulating a vector

    A VectorRef uniquely identifies a vector, and is only valid in
    combination with a VSA / VSAImplementation.
    """

    vector_id: Hashable
    """The unique identifier used for serialization"""

    def __init__(self, id: Hashable):
        """Creates a new VectorRef

        Args:
            id: the unique identifier or this VectorRef

        Note:
            This MUST only be used by a VSA or VSAImplementation.
        """

        self.id = id

    def __eq__(self, other: Any) -> bool:
        if type(self) == type(other):
            return self.id == other.id
        else:
            return False
