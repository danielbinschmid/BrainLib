from __future__ import annotations
from typing import List
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .meta_node_config import MetaNodeConfig
from .instance_meta_pipeline_config import InstanceMetaPipelineConfig


class MetaPipelineConfig:
    """
    Contains all necessary information about a single extended configuration of a meta pipeline.

    Default values which are not further specified can be found in the meta pipeline configuration scheme of the
    meta pipeline. Information regarding multiple values for one configuration parameter
    can be found in the extended configurations which is a list of MetaNodeConfig (see MetaNodeConfig).
    """

    pipeline: MetaPipeline
    """The associated pipeline."""
    extended_configs: List[MetaNodeConfig]
    """List of extended meta node configurations. The list only contains meta node configs for meta nodes, for which
            a set of configuration values is inserted."""

    def __init__(self, pipeline: MetaPipeline, extended_configs: List[MetaNodeConfig]):
        """Creates a new MetaNodeConfig instance.

        Args:
            pipeline: The associated meta pipeline.
            extended_configs: The set of extended meta node configuration for each meta node for which an extended
                configuration is required.
        """
        self.pipeline = pipeline
        self.extended_configs = extended_configs

    def create_instances(self) -> List[InstanceMetaPipelineConfig]:
        """Creates unambiguous configuration tuples with which the associated meta pipeline can be executed.

        Returns:
            list of InstanceMetaNodePipeline, thus a list of configuration compositions for which a meta pipeline can be
            executed."""
        # TODO: implement method
        raise NotImplementedError()
