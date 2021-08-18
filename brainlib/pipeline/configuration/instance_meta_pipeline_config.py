from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
import brainlib.pipeline.configuration.instance_meta_node_config as instance_meta_node_config


class InstanceMetaPipelineConfig:
    """
    Configuration instance for a meta pipeline.

    InstanceMetaNodeConfig is unambiguous - a MetaPipeline can be executed in a unequivocally way
    with this class. Consists of a list of InstanceMetaNodeConfig, which has the same number of elements as
    the pipeline itself. Every InstanceMetaNodeConfig is mapped to a corresponding MetaNode in the
    MetaPipeline.
    """

    pipeline: pipeline_meta_pipeline.MetaPipeline
    """The associated MetaPipeline"""
    node_configs: List[instance_meta_node_config.InstanceMetaNodeConfig]
    """The list of meta node configurations."""

    def __init__(
        self,
        pipeline: pipeline_meta_pipeline.MetaPipeline,
        node_configs: List[instance_meta_node_config.InstanceMetaNodeConfig],
    ):
        """Creates a new InstanceMetaPipelineConfig instance.

        Args:
            pipeline: The according meta pipeline.
            node_configs: The configuration meta node instances for each meta node of the meta pipeline."""
        for node_config in node_configs:
            if node_config.meta_node not in pipeline.meta_nodes:
                raise ValueError("node_config for a non existing meta node received")
        if len(node_configs) != len(
            {node_config.meta_node for node_config in node_configs}
        ):
            raise ValueError("received multiple node_config for same meta node")
        if len(pipeline.meta_nodes) != len(node_configs):
            raise ValueError("node_configs has not the same length as pipeline")
        self.pipeline = pipeline
        self.node_configs = node_configs

    def generate_id(self) -> str:
        # raise NotImplementedError()
        # TODO: implement or check whether it is used in brainlib class.
        return "not implemented"
