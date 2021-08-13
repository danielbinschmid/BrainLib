from __future__ import annotations
from typing import Optional, Any


class Key:
    """
    Used to allocate profiling results.

    Key is an object, which is used to allocate a profiling result regarding a specific
    identifier. Is in general used within a list/ tuple.
    """

    identifier: str
    """The name of the key value. Has to be specified to map the key value
            to a more comprehensive context."""
    value: Optional[Any]
    """The value of the key."""

    def __init__(self, identifier: str, value: Optional[Any]):
        """Creates a new Key instance.

        Args:
            identifier: The designation of the Key.
            value: The key value."""
        self.identifier = identifier
        self.value = value
