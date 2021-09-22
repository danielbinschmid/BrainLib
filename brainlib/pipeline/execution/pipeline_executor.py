from __future__ import annotations
from abc import ABC, abstractmethod
import brainlib
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline.meta_pipeline import MetaPipeline
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults


class PipelineExecutor(ABC):
    """Executes a MetaPipeline
    Must be thread-safe
    """

    @abstractmethod
    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: brainlib.Config,
    ) -> MetaPipelineResults:
        """Executes the pipeline

        Must be thread-safe

        Args:
            pipeline: The parsed pipeline to be executed.
            pipeline_config: The configuration with which the pipeline is executed.
            meta_pipeline: The meta pipeline of the pipeline.
            config: Defines profiling type interference and checks
        Returns:
            The results of the execution
        """
