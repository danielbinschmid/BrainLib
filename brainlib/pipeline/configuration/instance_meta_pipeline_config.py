from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
import brainlib.pipeline.configuration.instance_meta_node_config as instance_meta_node_config
import brainlib.pipeline.configuration.meta_pipeline_config_set as meta_pipeline_config_set
import brainlib.pipeline.configuration.meta_pipeline_config_set_like as meta_pipeline_config_set_like
import brainlib.pipeline.configuration.meta_pipeline_config as meta_pipeline_config
import brainlib.pipeline.configuration.meta_node_config as meta_node_config
import brainlib.pipeline.configuration.config_param_values as config_param_values


class InstanceMetaPipelineConfig(
    meta_pipeline_config_set_like.MetaPipelineConfigSetLike
):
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

    def to_meta_pipeline_config_set(
        self,
    ) -> meta_pipeline_config_set.MetaPipelineConfigSet:
        return meta_pipeline_config_set.MetaPipelineConfigSet(
            self.pipeline,
            [
                meta_pipeline_config.MetaPipelineConfig(
                    self.pipeline,
                    [
                        meta_node_config.MetaNodeConfig(
                            node_config.meta_node,
                            [
                                config_param_values.ConfigParamValues(
                                    identifier, [value]
                                )
                                for identifier, value in node_config.values.items()
                            ],
                        )
                        for node_config in self.node_configs
                    ],
                )
            ],
        )
