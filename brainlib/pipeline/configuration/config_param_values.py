from __future__ import annotations
from typing import Any, List


class ConfigParamValues:
    """
    A value set for a configuration parameter.

    After a configuration schema got specified, this class enables to
    assign a set of configuration parameter for one specific configuration parameter
    within the configuration schema.
    """

    identifier: str
    """The identifier of the according ConfigParam."""
    values: List[Any]
    """Set of values for the configuration parameter."""

    def __init__(self, identifier: str, values: List[Any]):
        """Creates a new ConfigParamValues instance.

        Args:
            identifier: The parameter which allocates the set of configuration values to the corresponding configuration
            parameter.
            values: The set of configuration values for the configuration parameter.
        """
        self.identifier = identifier
        self.values = values
