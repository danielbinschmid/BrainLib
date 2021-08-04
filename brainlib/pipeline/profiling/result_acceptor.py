from __future__ import annotations
from typing import List
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
import brainlib.pipeline.meta_node as meta_n
from .key import Key
from .key_result_mapping import KeyResultMapping
from .result import Result
from .meta_pipeline_results import MetaPipelineResults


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
    meta_pipeline_results: MetaPipelineResults

    def __init__(
        self, config_instance: InstanceMetaPipelineConfig, meta_node: meta_n.MetaNode
    ):
        """Creates a new ResultAcceptor instance.

        Args:
            config_instance: The configuration instance with which the pipeline got executed.
            meta_node: The associated meta node.

        Raises:

        """
        self.config_instance = config_instance
        self.meta_node = meta_node
        if self.meta_node.pipeline is None:
            raise Exception("meta node is not assigned to a meta pipeline")
        self.meta_pipeline_results = self.meta_node.pipeline.pipeline_results

    def create_result(self, keys: List[Key], result: Result) -> None:
        """Takes a list of Keys and creates a new KeyResultMapping using key templates from the KeyGenerator.
        The instantiated KeyResultMapping is sent to the MetaPipelineResults of the meta pipeline of the associated
        meta node."""
        # Uses KeyGenerator of self.meta_node.pipeline to generate Key
        global_keys = self.meta_node.pipeline.key_generator.to_global_key(
            config=self.config_instance, meta_node=self.meta_node
        )
        local_keys = self.meta_node.pipeline.key_generator.to_local_key(local_keys=keys)
        final_keys = self.meta_node.pipeline.key_generator.to_final_key(
            global_key=global_keys, local_key=local_keys, metric=result.metric
        )
        key_result_mapping = KeyResultMapping(final_keys, result)
        self.meta_pipeline_results.add_key_result_mapping(key_result=key_result_mapping)
