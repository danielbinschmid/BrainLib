from __future__ import annotations
from typing import List
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .meta_pipeline_config import MetaPipelineConfig


class MetaPipelineConfigSet:
    """
    Set of extended configurations of a meta pipeline.

    Collects extended configurations which are unrelated to each other for a given pipeline.
    """

    pipeline: MetaPipeline
    """The associated meta pipeline."""
    configs: List[MetaPipelineConfig]
    """The set of meta pipeline configurations."""

    def __init__(self, pipeline: MetaPipeline, configs: List[MetaPipelineConfig]):
        """Creates a new MetaPipelineConfigSet instance.

        Args:
            pipeline: The associated meta pipeline.
            configs: The set of extended configurations."""
        self.pipeline = pipeline
        self.configs = configs
