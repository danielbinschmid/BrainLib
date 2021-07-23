from __future__ import annotations
from typing import List
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.meta_pipeline import MetaPipeline
from brainlib.pipeline.meta_node import MetaNode
from .key import Key


class KeyGenerator:
    """
    Generates Key tuples/ list of Keys.

    Provides static methods for Key tuple generation to ensure uniformity of the Key tuples.
    """

    @staticmethod
    def to_key(
        config: InstanceMetaPipelineConfig, pipeline: MetaPipeline, meta_node: MetaNode
    ) -> List[Key]:
        """Maps a global pipeline context to a uniform Key tuple template.

        Args:
            config: The according meta pipeline configuration instance, in which the profiling result is created.
            pipeline: The according meta pipeline.
            meta_node: The regarding meta node.
        """
        # TODO implement method
        raise NotImplementedError()
