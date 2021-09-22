from __future__ import annotations
from typing import Optional, Any, Type
from brainlib.pipeline.variable import Variable


class ConfigParam:
    """One configuration parameter for the configuration schema.

    Used for defining a configuration schema.
    Has an identifier, parameter type and an optional default value. The identifier and the
    parameter type is modelled via Variable class. The identifier string can be accessed via
    identifier class property and the type via var_type class property.
    """

    variable: Variable
    """Defines the identifier and parameter type."""
    default_value: Optional[Any]
    """Optional default value."""

    def __init__(self, variable: Variable, default_value: Optional[Any] = None):
        """Creates a new ConfigParam instance.

        Args:
            variable: Design time information of the parameter.
            default_value: Value for default configuration purposes, defaults to None
        """
        self.variable = variable
        self.default_value = default_value

    @property
    def identifier(self) -> str:
        """Returns the identifier of the variable"""
        return self.variable.identifier

    @property
    def var_type(self) -> Type:
        """Returns the variable type of the variable"""
        return self.variable.var_type
