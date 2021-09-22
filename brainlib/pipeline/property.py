from __future__ import annotations
from typing import Type
from .variable import Variable
import brainlib.pipeline.adapter as brainlib_adapter


class Property:
    """
    Element of an Adapter which represents a single variable.

    Can be connected to property of the oppositional type via Connection.
    """

    variable: Variable
    """The Variable of the property."""
    adapter: brainlib_adapter.Adapter
    """The adapter to which the property belongs to"""

    def __init__(self, variable: Variable):
        self.variable = variable

    @property
    def identifier(self) -> str:
        """Returns the identifier of the variable."""
        return self.variable.identifier

    @property
    def var_type(self) -> Type:
        """Returns the variable type of the variable."""
        return self.variable.var_type


class InputProperty(Property):
    """
    Implements Property for InputAdapter and thus represents a variable element of an input adapter.

    Can be connected to a output property via Connection.
    """

    adapter: brainlib_adapter.InputAdapter
    """The adapter to which this property belongs to."""

    def __init__(self, variable: Variable):
        """Creates a new InputProperty instance.

        Args:
            variable: The associated variable."""
        super().__init__(variable)


class OutputProperty(Property):
    """
    Implements Property for OutputAdapter and thus represents a variable element of an output adapter.

    Can be connected to an input property via Connection.
    """

    adapter: brainlib_adapter.OutputAdapter
    """The adapter to which this property belongs to."""

    def __init__(self, variable: Variable):
        """Creates a new OutputProperty instance.

        Args:
            variable: The associated variable.
        """
        super().__init__(variable)
