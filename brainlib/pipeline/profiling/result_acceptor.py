from __future__ import annotations
from typing import List
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
import brainlib.pipeline.meta_node as meta_n
from .key import Key
from .result import Result


class ResultAcceptor:
    """
    Intercepts profiling results during pipeline execution.

    Intercepts profiling results from a Task, adds the global context and sends it to the according MetaPipelineResults.
    Global context is from which configuration instance and meta node the profiling result originates from.
    """

    config_instance: InstanceMetaPipelineConfig
    """The configuration instance of a pipeline, for which the results are received."""
    meta_node: meta_n.MetaNode
    """The according MetaNode."""

    def __init__(
        self, config_instance: InstanceMetaPipelineConfig, meta_node: meta_n.MetaNode
    ):
        """Creates a new ResultAcceptor instance.

        Args:
            config_instance: The configuration instance with which the pipeline got executed.
            meta_node: The associated meta node."""
        self.config_instance = config_instance
        self.meta_node = meta_node

    def create_result(self, keys: List[Key], result: Result):
        """Takes a list of Keys and creates a new KeyResultMapping using key templates from the KeyGenerator.
        The instantiated KeyResultMapping is sent to the MetaPipelineResults of the meta pipeline of the associated
        meta node."""
        # TODO implement method
        raise NotImplementedError
