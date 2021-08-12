from __future__ import annotations
import brainlib.pipeline.meta_node as pipeline_meta_node
from typing import Any, Dict


class InstanceMetaNodeConfig:
    """
    Configuration instance for a meta node.

    InstanceMetaNodeConfig is unambiguous - a MetaNode can be executed in a unequivocally way
    with the information provided by this class.
    """

    meta_node: pipeline_meta_node.MetaNode
    """The according MetaNode."""
    values: Dict[str, Any]
    """The values for the configuration parameters."""

    def __init__(self, meta_node: pipeline_meta_node.MetaNode, values: Dict[str, Any]):
        """Creates a new InstanceMetaNodeConfig instance.

        Args:
            meta_node: The meta node, for which the meta node configuration instance is for.
            values: The parameter values for each configuration parameter of the meta node.

        Raises:
            CanNotConvertToStringException if a configuration value can not be converted to a string.
        """
        self.meta_node = meta_node
        for value in values.values():
            if not callable(type(value).__str__):
                raise CanNotConvertToStringException(
                    "A value within the given configuration values can not be converted to string"
                )
        self.values = values


class CanNotConvertToStringException(Exception):
    """A value within the given configuration values can not be converted to string."""
