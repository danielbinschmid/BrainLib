from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_node as pipeline_meta_node


class MetaPipeline:
    """
    List of MetaNodes.

    Defines a pipeline as a directed, acyclic graph of MetaNodes.
    """

    name_id: str
    """Identifier of the MetaPipeline."""
    meta_nodes: List[pipeline_meta_node.MetaNode]
    """The list of MetaNodes out of which the meta pipeline consists of."""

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
