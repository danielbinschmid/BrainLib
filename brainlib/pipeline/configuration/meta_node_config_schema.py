from __future__ import annotations
from typing import Dict
from .config_param import ConfigParam


class MetaNodeConfigSchema:
    """
    Defines the configuration scheme of a meta node.

    Contains configuration parameter (ConfigParam) for a meta node and therefore defines what parameter a meta node
    needs for configuration.
    """

    config_params: Dict[str, ConfigParam]
    """Dictionary of configuration parameter for the meta node."""

    def __init__(self, config_params: Dict[str, ConfigParam]):
        """Creates a new MetaNodeConfigSchema instance.

        Args:
            config_params: The configuration parameter which are required to execute the associated meta node."""
        self.config_params = config_params
