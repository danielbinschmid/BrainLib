from __future__ import annotations
from typing import Type
import abc
from .variable import Variable
import brainlib.pipeline.adapter as brainlib_adapter


class Property(metaclass=abc.ABCMeta):
    """
    Element of a Adapter which represents a single variable.

    Can be connected to property of the oppositional type via Connection.
    """

    variable: Variable
    """The Variable of the property."""

    @classmethod
    def __subclasshook__(cls, subclass):
        # TODO: check that subclass.variable is Variable instance
        return hasattr(subclass, "variable")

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
    Implements Property for InputAdapter and thus represents a variable element of a input adapter.

    Can be connected to a output property via Connection.
    """

    adapter: brainlib_adapter.InputAdapter
    """The adapter to which this property belongs to."""

    def __init__(self, variable: Variable):
        """Creates a new InputProperty instance.

        Args:
            variable: The associated variable."""
        self.variable = variable


class OutputProperty(Property):
    """
    Implements Property for OutputAdapter and thus represents a variable element of an output adapter.

    Can be connected to a input property via Connection.
    """

    adapter: brainlib_adapter.OutputAdapter
    """The adapter to which this property belongs to."""

    def __init__(self, variable: Variable):
        """Creates a new OutputProperty instance.

        Args:
            variable: The associated variable.
            adapter: The output adapter to which this output property belongs to."""
        self.variable = variable
