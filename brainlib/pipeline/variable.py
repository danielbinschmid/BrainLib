from __future__ import annotations
from typing import Type


class Variable:
    """
    A design time representation of a variable.

    Consists of a variable name and a variable type. It doesn't contain a concrete value for the variable.
    """

    identifier: str
    """The identifier of the variable."""
    var_type: Type
    """The type of the variable."""

    def __init__(self, identifier: str, var_type: Type):
        """Creates a new variable instance.

        Args:
            identifier: Label of the variable.
            var_type: The variable type."""
        self.identifier = identifier
        self.var_type = var_type
