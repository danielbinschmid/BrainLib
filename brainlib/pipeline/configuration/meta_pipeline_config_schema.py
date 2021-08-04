from __future__ import annotations
from typing import List
from .meta_node_config_schema import MetaNodeConfigSchema
from .instance_meta_pipeline_config import InstanceMetaPipelineConfig
from brainlib.pipeline.meta_pipeline import MetaPipeline


class MetaPipelineConfigSchema:
    """Contains all information about the configuration scheme of a meta pipeline.

    Consists of a list of configuration schemes for each meta node of the associated pipeline.
    """

    node_schemes: List[MetaNodeConfigSchema]
    """List of configuration schemes for each meta node.
    Must have the same number of elements as the number of meta nodes in the associated meta pipeline."""

    def __init__(self, node_schemes: List[MetaNodeConfigSchema]):
        """Creates a new MetaPipelineConfigSchema instance.

        Args:
            node_schemes: The configuration schemes for each meta node in the pipeline."""
        self.node_schemes = node_schemes
        # TODO: order node_schemes such that it has the same order as the meta nodes in meta pipeline

    def create_default_instance(self) -> InstanceMetaPipelineConfig:
        pipeline = self.node_schemes[0].meta_node.pipeline
        if pipeline is None:
            raise Exception("Meta node not assigned to a meta pipeline")
        for i in range(len(pipeline.meta_nodes)):
            assert self.node_schemes[i] == pipeline.meta_nodes[i]
        return InstanceMetaPipelineConfig(pipeline, [node_config_scheme.create_default_instance()
                                                          for node_config_scheme in self.node_schemes])

