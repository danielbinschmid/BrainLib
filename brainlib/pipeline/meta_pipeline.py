from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_node as pipeline_meta_node
import brainlib.pipeline.profiling.key_generator as pipeline_key_generator
from brainlib.pipeline.configuration.meta_pipeline_config_schema import MetaPipelineConfigSchema
import brainlib.pipeline.profiling.meta_pipeline_results as pipeline_meta_pipeline_results
class MetaPipeline:
    """
    List of MetaNodes.

    Defines a pipeline as a directed, acyclic graph of MetaNodes.
    """

    name_id: str
    """Identifier of the MetaPipeline."""
    meta_nodes: List[pipeline_meta_node.MetaNode]
    """The list of MetaNodes out of which the meta pipeline consists of."""
    key_generator: pipeline_key_generator.KeyGenerator
    """The key generator of a meta node. Is used to collect local keys of profiling results collected within the meta 
    node."""
    config_schema: MetaPipelineConfigSchema
    pipeline_results: pipeline_meta_pipeline_results.MetaPipelineResults

    def __init__(self, name_id: str, meta_nodes: List[pipeline_meta_node.MetaNode]):
        """Creates a new meta pipeline instance.

        Args:
            name_id: The identifier of the meta pipeline. Is required to uniquely identify the pipeline among others
                in one Instance.
            meta_nodes: The meta nodes of which the pipeline consists of. Since the meta pipeline is an acyclic
                directed graph, the order of the lists represents the execution order of the pipeline."""
        self.name_id = name_id
        self.meta_nodes = meta_nodes
        for meta_node in meta_nodes:
            meta_node.pipeline = self
        # TODO: Automatically make id's of meta nodes unique
        self.key_generator = pipeline_key_generator.KeyGenerator(self)
        # TODO: generate InstanceMetaPipelineConfig from InstanceNodeConfigs
        self.config_schema = MetaPipelineConfigSchema([meta_node.config_schema for meta_node in meta_nodes])
        self.pipeline_results = pipeline_meta_pipeline_results.MetaPipelineResults(self, results=[])
