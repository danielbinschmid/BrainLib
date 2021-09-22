from __future__ import annotations
from typing import List, Optional
from .meta_node_config_schema import MetaNodeConfigSchema
import brainlib.pipeline.configuration.instance_meta_pipeline_config as pipeline_instance_meta_pipeline_config
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline


class MetaPipelineConfigSchema:
    """Contains all information about the configuration scheme of a meta pipeline.

    Consists of a list of configuration schemes for each meta node of the associated pipeline.
    """

    pipeline: pipeline_meta_pipeline.MetaPipeline
    """Associated MetaPipeline"""
    node_schemes: List[MetaNodeConfigSchema]
    """List of configuration schemes for each meta node.
    Must have the same number of elements as the number of meta nodes in the associated meta pipeline."""

    def __init__(self, pipeline: pipeline_meta_pipeline.MetaPipeline):
        """Creates a new MetaPipelineConfigSchema instance.

        Args:
            pipeline: Associated MetaPipeline
        """
        self.node_schemes = [
            meta_node.config_schema for meta_node in pipeline.meta_nodes
        ]
        self.pipeline = pipeline

    def create_default_instance(
        self,
    ) -> Optional[pipeline_instance_meta_pipeline_config.InstanceMetaPipelineConfig]:
        """Creates a default configuration instance.

        Creates a default configuration instance based on the default values of the underlying meta node config
            schemes. Returns None if self.node_schemes is empty List.

        Returns: Default instance which is None if node_schemes is empty."""
        if len(self.node_schemes) == 0:
            return None

        for i in range(len(self.pipeline.meta_nodes)):
            assert self.node_schemes[i].meta_node == self.pipeline.meta_nodes[i]
        return pipeline_instance_meta_pipeline_config.InstanceMetaPipelineConfig(
            self.pipeline,
            [
                node_config_scheme.create_default_instance()
                for node_config_scheme in self.node_schemes
            ],
        )
