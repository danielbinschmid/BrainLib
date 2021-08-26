from __future__ import annotations
from collections.abc import Hashable
from typing import Any
import brainlib.vsa.vsa_implementation as vsa_implementation


class VectorRef:
    """A reference encapsulating a vector

    A VectorRef uniquely identifies a vector, and is only valid in
    combination with a VSA / VSAImplementation.
    """

    vector_id: Hashable
    """The unique identifier used for serialization"""

    def __init__(self, id_: Hashable):
        """Creates a new VectorRef

        Args:
            id_: the unique identifier or this VectorRef

        Note:
            This MUST only be used by a VSA or VSAImplementation.
        """

        self.id = id_

    def __eq__(self, other: Any) -> bool:
        if type(self) == type(other):
            return self.id == other.id
        else:
            return False

    def __hash__(self) -> int:
        return hash(self.vector_id)


class InternalVectorRef(VectorRef):
    """A reference to a vector
    Also has an update counter, and an owning VSAImplementation
    """

    update_counter: int = 0
    """Counter used for synchronization between multiple VSAImplementations"""
    owning_implementation: vsa_implementation.VSAImplementation
    """The VSAImplementation which last made changes on the VectorRef"""

    def __init__(
        self, id_: Hashable, owning_implementation: vsa_implementation.VSAImplementation
    ):
        """Creates a new VectorRef

        Args:
            id_: the unique identifier or this VectorRef

        Note:
            This MUST only be used by a VSA or VSAImplementation.
        """

        super().__init__(id_)
        self.owning_implementation = owning_implementation
