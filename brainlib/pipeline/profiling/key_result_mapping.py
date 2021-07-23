from __future__ import annotations
from typing import List
from .key import Key
from .result import Result


class KeyResultMapping:
    """
    Key Result Tuple.

    Maps a Key tuple/ list of Keys to a profiling Result, thus gives a profiling result context.
    """

    keys: List[Key]
    """Key tuple/ list of Keys"""
    result: Result
    """The profiling result."""

    def __init__(self, keys: List[Key], result: Result):
        """Creates a new KeyResultMapping instance.

        Args:
            keys: The Key tuple, which maps the profiling results to its context.
            result: The profiling result."""
        self.keys = keys
        self.result = result
