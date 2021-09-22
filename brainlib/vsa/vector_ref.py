from __future__ import annotations
from collections.abc import Hashable
from typing import Any


class VectorRef:
    """A reference encapsulating a vector

    A VectorRef uniquely identifies a vector, and is only valid in
    combination with a VSA / VSAImplementation.
    """

    id: Hashable
    """The unique identifier used for serialization"""
    unnormalized: bool
    """If True, the vector represents an unnormalized vector"""

    def __init__(self, id_: Hashable, unnormalized: bool):
        """Creates a new VectorRef

        Args:
            id_: the unique identifier or this VectorRef
            unnormalized: If True, the vector is unnormalized

        Note:
            This MUST only be used by a VSA or VSAImplementation.
        """

        self.id = id_
        self.unnormalized = unnormalized

    def __eq__(self, other: Any) -> bool:
        if type(self) == type(other):
            return self.id == other.id
        else:
            return False

    def __hash__(self) -> int:
        return hash(self.id)


class InternalVectorRef(VectorRef):
    """A reference to a vector
    Also has an update counter, and an owning VSAImplementation
    """

    update_counter: int = 0
    """Counter used for synchronization between multiple VSAImplementations"""
    owning_implementation: Any  # VSAImplementation, however not possible due to circular imports
    """The VSAImplementation which last made changes on the VectorRef"""
    reference_counter: int = 0
    """Used to count references which must be maintained, even if the user looses all references to 
    the VectorRef, mainly stores. E.g., if a store stores a InternalVectorRef, it has to increment this number"""

    def __init__(
        self,
        id_: Hashable,
        unnormalized: bool,
        owning_implementation: Any,
    ):
        """Creates a new VectorRef

        Args:
            id_: the unique identifier or this VectorRef
            unnormalized: If True, the vector is unnormalized

        Note:
            This MUST only be used by a VSA or VSAImplementation.
        """

        super().__init__(id_, unnormalized)
        self.owning_implementation = owning_implementation
