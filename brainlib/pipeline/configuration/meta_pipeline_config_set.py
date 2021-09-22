from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_pipeline as meta_pipeline
from .meta_pipeline_config import MetaPipelineConfig
import brainlib.pipeline.configuration.instance_meta_pipeline_config as instance_meta_pipeline_config
from .meta_pipeline_config_set_like import MetaPipelineConfigSetLike


class MetaPipelineConfigSet(MetaPipelineConfigSetLike):
    """
    Set of extended configurations of a meta pipeline.

    Collects extended configurations which are unrelated to each other for a given pipeline.
    """

    pipeline: meta_pipeline.MetaPipeline
    """The associated meta pipeline."""
    configs: List[MetaPipelineConfig]
    """The set of meta pipeline configurations."""

    def __init__(
        self, pipeline: meta_pipeline.MetaPipeline, configs: List[MetaPipelineConfig]
    ):
        """Creates a new MetaPipelineConfigSet instance.

        Args:
            pipeline: The associated meta pipeline.
            configs: The set of extended configurations."""
        self.pipeline = pipeline
        self.configs = configs

    def create_instances(
        self,
    ) -> List[instance_meta_pipeline_config.InstanceMetaPipelineConfig]:
        """Creates pipeline configuration instances from the given pipeline configurations.

        Returns: List of InstanceMetaPipelineConfig for the according meta pipeline, which can be used to execute
        the pipeline."""
        instances_total = []
        for pipeline_config in self.configs:
            instances_local = pipeline_config.create_instances()
            for instance in instances_local:
                instances_total.append(instance)
        return instances_total

    def to_meta_pipeline_config_set(self) -> MetaPipelineConfigSet:
        return self
