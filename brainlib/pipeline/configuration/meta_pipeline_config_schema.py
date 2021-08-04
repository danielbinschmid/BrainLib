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

    def create_default_instance(self, meta_pipeline: MetaPipeline) -> InstanceMetaPipelineConfig:
        return InstanceMetaPipelineConfig(meta_pipeline, [node_config_scheme.create_default_instance()
                                                          for node_config_scheme in self.node_schemes])

