from __future__ import annotations
from typing import List, Set
import brainlib.pipeline.meta_node as pipeline_meta_node
import brainlib.pipeline.profiling.key_generator as pipeline_key_generator
from brainlib.pipeline.configuration.meta_pipeline_config_schema import (
    MetaPipelineConfigSchema,
)
import brainlib.pipeline.profiling.meta_pipeline_results as pipeline_meta_pipeline_results


class MetaPipeline:
    """
    List of MetaNodes.

    Defines a pipeline as a directed, acyclic graph of MetaNodes.
    """

    id: str
    """Identifier of the MetaPipeline."""
    description: str
    """Describes what the MetaPipeline is for"""
    meta_nodes: List[pipeline_meta_node.MetaNode]
    """The list of MetaNodes out of which the meta pipeline consists of."""
    key_generator: pipeline_key_generator.KeyGenerator
    """The key generator of a meta node. Is used to collect local keys of profiling results collected within the meta 
    node."""
    config_schema: MetaPipelineConfigSchema
    """Contains the config schemas for all MetaNodes"""

    def __init__(
        self, id_: str, meta_nodes: List[pipeline_meta_node.MetaNode], description=""
    ):
        """Creates a new meta pipeline instance.

        Args:
            id_: The identifier of the meta pipeline. Is required to uniquely identify the pipeline among others
                in one Instance.
            meta_nodes: The meta nodes of which the pipeline consists of. Since the meta pipeline is an acyclic
                directed graph, the order of the lists represents the execution order of the pipeline.
                Must have different ids
            description: Describes what this MetaPipeline is for

        Raises:
            NonUniqueMetaNodeIdException: If multiple MetaNodes have the same id
        """

        meta_node_ids: Set[str] = set()
        for meta_node in meta_nodes:
            if meta_node.id in meta_node_ids:
                raise NonUniqueMetaNodeIdException(
                    f"Multiple MetaNodes with id {meta_node.id}"
                )
            else:
                meta_node_ids.add(meta_node.id)

        self.id = id_
        self.meta_nodes = meta_nodes
        for meta_node in meta_nodes:
            meta_node.pipeline = self
        self.config_schema = MetaPipelineConfigSchema(self)
        self.key_generator = pipeline_key_generator.KeyGenerator(self)

        self.pipeline_results = pipeline_meta_pipeline_results.MetaPipelineResults(
            self, results=[]
        )


class NonUniqueMetaNodeIdException(Exception):
    """Thrown to indicate that multiple MetaNodes have the same id"""
