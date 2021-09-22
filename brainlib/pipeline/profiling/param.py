from __future__ import annotations
from typing import Optional, Any, Type


class Param:
    """Key or result with a static type

    Can be used to provide a static type with a key or result
    so that further added keys or results can be type checked
    """

    value: Optional[Any]
    """Value of the key or result"""
    var_type: Optional[Type]
    """Type of the key or result"""

    def __init__(self, value: Optional[Any], var_type: Optional[Type]):
        """Creates a new Result instance.

        Args:
            value: Value of the key or result.
            var_type: Type of the key or result
        """

        self.value = value
        self.var_type = var_type
