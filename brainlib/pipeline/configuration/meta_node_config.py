from __future__ import annotations
from typing import List
from brainlib.pipeline.meta_node import MetaNode
from .config_param_values import ConfigParamValues
from .instance_meta_node_config import InstanceMetaNodeConfig
from .meta_node_config_schema import MetaNodeConfigSchema


class MetaNodeConfig:
    """
    Contains information about a single extended configuration of a meta node.

    When for a meta node, which contains a configuration schema, multiple values for one configuration parameter
    are meant to be tested, a MetaNodeConfig can be instantiated. It contains a list of values for each configuration
    parameter of the associated meta node.
    """

    meta_node: MetaNode
    """The associated meta node."""
    extended_params: List[ConfigParamValues]
    """The sets of values for corresponding configuration parameter. Each ConfigParamValues has to contain the 
            identifier of an existing ConfigParam in the associated meta node."""

    def __init__(self, meta_node: MetaNode, extended_params: List[ConfigParamValues]):
        """Creates a new MetaNodeConfig instance.

        Args:
            meta_node: The associated meta node.
            extended_params: The set of values for each extended configuration parameter.
        """
        self.meta_node = meta_node
        for config_param_values in extended_params:
            if (
                config_param_values.identifier
                not in meta_node.config_schema.config_params
            ):
                raise ValueError(
                    "Fail to associate ConfigParamValues identifier of extended_params to config_params in"
                    "meta node schema."
                )
        self.extended_params = extended_params

    @property
    def schema(self) -> MetaNodeConfigSchema:
        """(MetaNodeConfigSchema): Returns the config_schema of the associated meta node."""
        return self.meta_node.config_schema

    def create_instances(self) -> List[InstanceMetaNodeConfig]:
        """Creates unambiguous configuration tuples with which the associated meta node can be executed.

        Returns:
            list of InstanceMetaNodeConfig, thus a list of configuration compositions for which a meta node can be
                executed."""
        # TODO implement method
        raise NotImplementedError()
