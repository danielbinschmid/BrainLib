from __future__ import annotations
from typing import List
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

        def check_id_uniqueness(ids: List[str]) -> bool:
            """Returns True if all ids are unique, False if not"""
            all_ids_unique = True
            for this_id in ids:
                if all_ids_unique:
                    other_ids = ids.copy()
                    other_ids.remove(this_id)
                    all_ids_unique = not any(
                        this_id == other_id for other_id in other_ids
                    )
            return all_ids_unique

        def identify_not_unique_meta_node_id(
            nodes: List[pipeline_meta_node.MetaNode],
        ) -> Optional[MetaNode]:
            for this_meta_node in nodes:
                for other_meta_node in nodes:
                    if (
                        this_meta_node.id == other_meta_node.id
                        and this_meta_node != other_meta_node
                    ):
                        return this_meta_node
            return None

        while not check_id_uniqueness([meta_node.id for meta_node in meta_nodes]):
            meta_node_with_not_unique_id = identify_not_unique_meta_node_id(meta_nodes)
            assert meta_node_with_not_unique_id is not None
            for i in range(1, len(meta_node_with_not_unique_id) + 1):
                if (
                    meta_node_with_not_unique_id.id[int(-1 * i)].isdigit()
                    and meta_node_with_not_unique_id.id[int(-1 * (i + 1))] == "_"
                ):
                    digit = meta_node_with_not_unique_id.id[int(-1 * i) :]
                    assert isinstance(digit, int)
                    meta_node_with_not_unique_id.id = (
                        meta_node_with_not_unique_id[: int(-1 * i)]
                        + "_"
                        + str(digit + 1)
                    )

        self.name_id = name_id
        self.meta_nodes = meta_nodes
        for meta_node in meta_nodes:
            meta_node.pipeline = self
        self.config_schema = MetaPipelineConfigSchema(
            [meta_node.config_schema for meta_node in meta_nodes]
        )
        self.key_generator = pipeline_key_generator.KeyGenerator(self)

        self.pipeline_results = pipeline_meta_pipeline_results.MetaPipelineResults(
            self, results=[]
        )
