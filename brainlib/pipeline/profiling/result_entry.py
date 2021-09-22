from __future__ import annotations
from typing import Any, Type, Optional


class ResultEntry:
    """
    Defines a profiling result object.

    Since it will be checked whether the result has the correct metric type, this class additionally consists of the
    metric identifier and the result type.
    """

    identifier: str
    """Identifier of the key or result"""
    prefix: Optional[str]
    """Optional prefix for the identifier"""
    value: Optional[Any]
    """Value of the key or result"""
    var_type: Optional[Type]
    """Type of the key or result"""

    def __init__(
        self,
        identifier: str,
        prefix: Optional[str],
        value: Optional[Any],
        var_type: Optional[Type],
    ):
        """Creates a new Result instance.

        Args:
            identifier: Identifier of the key or result
            prefix: Optional prefix for the identifier
            value: Value of the key or result.
            var_type: Type of the key or result
        """

        self.identifier = identifier
        self.prefix = prefix
        self.value = value
        self.var_type = var_type

    def full_identifier(self, prefixes: bool):
        """Creates the full identifier

        If no prefix is available, prefixes is ignored

        Args:
            prefixes: Whether key identifier prefixes should be used.

        Returns:
            The full identifier
        """

        if self.prefix is None or not prefixes:
            return self.identifier
        else:
            return f"{self.prefix}:{self.identifier}"
