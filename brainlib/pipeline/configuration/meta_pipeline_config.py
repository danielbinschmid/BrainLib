from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_pipeline as meta_pipeline
from .meta_node_config import MetaNodeConfig
import brainlib.pipeline.configuration.instance_meta_pipeline_config as instance_meta_pipeline_config
import brainlib.pipeline.configuration.instance_meta_node_config as instance_meta_node_config
import brainlib.pipeline.configuration.meta_pipeline_config_set as meta_pipeline_config_set
import brainlib.pipeline.configuration.meta_pipeline_config_set_like as meta_pipeline_config_set_like


class MetaPipelineConfig(meta_pipeline_config_set_like.MetaPipelineConfigSetLike):
    """
    Contains all necessary information about a single extended configuration of a meta pipeline.

    Default values which are not further specified can be found in the meta pipeline configuration scheme of the
    meta pipeline. Information regarding multiple values for one configuration parameter
    can be found in the extended configurations which is a list of MetaNodeConfig (see MetaNodeConfig).
    """

    pipeline: meta_pipeline.MetaPipeline
    """The associated pipeline."""
    extended_configs: List[MetaNodeConfig]
    """List of extended meta node configurations. The list only contains meta node configs for meta nodes, for which
            a set of configuration values is inserted."""

    def __init__(
        self,
        pipeline: meta_pipeline.MetaPipeline,
        extended_configs: List[MetaNodeConfig],
    ):
        """Creates a new MetaNodeConfig instance.

        Args:
            pipeline: The associated meta pipeline.
            extended_configs: The set of extended meta node configuration for each meta node for which an extended
                configuration is required.
        """
        self.pipeline = pipeline
        self.extended_configs = extended_configs

    def create_instances(
        self,
    ) -> List[instance_meta_pipeline_config.InstanceMetaPipelineConfig]:
        """Creates unambiguous configuration tuples with which the associated meta pipeline can be executed.

        Returns:
            list of InstanceMetaNodePipeline, thus a list of configuration compositions for which a meta pipeline can be
            executed."""
        instances_pipeline = [[]]
        # iterate through meta nodes, do instance creation iteratively
        for meta_node in self.pipeline.meta_nodes:
            # check if there exist any extended config which corresponds to the current meta node
            extend = any(
                extended_config.meta_node == meta_node
                for extended_config in self.extended_configs
            )
            if extend:
                # check which extended config corresponds to the current meta node
                for extended_config in self.extended_configs:
                    if extended_config.meta_node == meta_node:
                        # create new config pipeline instances for each InstanceNodeConfig
                        instances_pipeline_new = []
                        for instance_pipeline in instances_pipeline:
                            for (
                                instance_node_config
                            ) in extended_config.create_instances():
                                new_instance_pipeline = instance_pipeline.copy()
                                new_instance_pipeline.append(instance_node_config)
                                instances_pipeline_new.append(new_instance_pipeline)
                        instances_pipeline = instances_pipeline_new.copy()
            else:
                # else just append default values to each instance pipeline configuration
                instances_pipeline_new = []
                for instance_pipeline in instances_pipeline:
                    # create list of default values
                    instance_node_config = instance_meta_node_config.InstanceMetaNodeConfig(
                        meta_node,
                        {
                            identifier: meta_node.config_schema.config_params[
                                identifier
                            ].default_value
                            for identifier in meta_node.config_schema.config_params.keys()
                        },
                    )
                    instance_pipeline.append(instance_node_config)
                    instances_pipeline_new.append(instance_pipeline)
                instances_pipeline = instances_pipeline_new
        return_instances = []
        for node_configs in instances_pipeline:
            return_instances.append(
                instance_meta_pipeline_config.InstanceMetaPipelineConfig(
                    self.pipeline, node_configs
                )
            )
        return return_instances

    def to_meta_pipeline_config_set(
        self,
    ) -> meta_pipeline_config_set.MetaPipelineConfigSet:
        return meta_pipeline_config_set.MetaPipelineConfigSet(self.pipeline, [self])
