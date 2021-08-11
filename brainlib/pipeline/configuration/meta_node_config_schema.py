from __future__ import annotations
from typing import Dict, Optional
from .config_param import ConfigParam
from .instance_meta_node_config import InstanceMetaNodeConfig
import brainlib.pipeline.meta_node as pipeline_meta_node


class MetaNodeConfigSchema:
    """
    Defines the configuration scheme of a meta node.

    Contains configuration parameter (ConfigParam) for a meta node and therefore defines what parameter a meta node
    needs for configuration.
    """

    config_params: Dict[str, ConfigParam]
    """Dictionary of configuration parameter for the meta node."""
    meta_node: Optional[pipeline_meta_node.MetaNode]

    def __init__(
        self,
        config_params: Dict[str, ConfigParam]
    ):
        """Creates a new MetaNodeConfigSchema instance.

        Args:
            config_params: The configuration parameter which are required to execute the associated meta node."""
        self.config_params = config_params
        self.meta_node = None

    def create_default_instance(self) -> InstanceMetaNodeConfig:
        return InstanceMetaNodeConfig(
            self.meta_node,
            {
                key: self.config_params[key].default_value
                for key in self.config_params.keys()
            },
        )

    def __copy__(self) -> MetaNodeConfigSchema:
        return MetaNodeConfigSchema(self.config_params)

