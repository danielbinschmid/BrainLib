from __future__ import annotations
from typing import List
from .result_entry import ResultEntry
from collections import Counter


class KeyResultMapping:
    """
    Key Result Tuple.

    Maps a Key tuple/ list of Keys to a profiling Result, thus gives a profiling result context.
    """

    keys: List[ResultEntry]
    """Key list of Keys"""
    result: ResultEntry
    """The profiling result."""

    def __init__(self, keys: List[ResultEntry], result: ResultEntry):
        """Creates a new KeyResultMapping instance.

        Args:
            keys: The Key tuple, which maps the profiling results to its context.
            result: The profiling result.
        """

        self.keys = keys
        self.result = result

        duplicates = [
            key
            for key, count in Counter(key.identifier for key in keys).items()
            if count > 1
        ]
        if len(duplicates) > 0:
            raise DuplicateKeyException(
                f"The following keys are duplicated: {duplicates}"
            )


class DuplicateKeyException(Exception):
    """Raised, if multiple keys have the same identifier"""
