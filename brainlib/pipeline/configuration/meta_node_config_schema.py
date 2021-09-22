from __future__ import annotations
from typing import Dict, Optional, Tuple, Type, Any
from .config_param import ConfigParam
import brainlib.pipeline.configuration.instance_meta_node_config as pipeline_instance_meta_node_config
import brainlib.pipeline.meta_node as pipeline_meta_node
from brainlib.pipeline.variable import Variable


class MetaNodeConfigSchema:
    """
    Defines the configuration scheme of a meta node.

    Contains configuration parameter (ConfigParam) for a meta node and therefore defines what parameter a meta node
    needs for configuration.
    """

    config_params: Dict[str, ConfigParam]
    """Dictionary of configuration parameter for the meta node."""
    meta_node: Optional[pipeline_meta_node.MetaNode]
    """The meta node corresponding to this schema."""

    def __init__(self, config_params: Dict[str, Tuple[Type, Optional[Any]]]):
        """Creates a new MetaNodeConfigSchema instance.

        Args:
            config_params: A dictionary with ConfigParam identifier as keys, and a Tuple consisting of the Type and
            the optional default value as values."""
        self.config_params = {}
        for id_ in config_params:
            (var_type, default_value) = config_params[id_]
            self.config_params[id_] = ConfigParam(
                Variable(id_, var_type), default_value
            )
        self.meta_node = None

    def create_default_instance(
        self,
    ) -> pipeline_instance_meta_node_config.InstanceMetaNodeConfig:
        """Creates a default instance using the default parameters.

        Returns: The default InstanceMetaNodeConfig."""
        return pipeline_instance_meta_node_config.InstanceMetaNodeConfig(
            self.meta_node,
            {
                key: self.config_params[key].default_value
                for key in self.config_params.keys()
            },
        )

    def __copy__(self) -> MetaNodeConfigSchema:
        """Copies this meta node config schema."""
        params = {}
        for id in self.config_params:
            params[id] = (
                self.config_params[id].var_type,
                self.config_params[id].default_value,
            )
        return MetaNodeConfigSchema(params)
