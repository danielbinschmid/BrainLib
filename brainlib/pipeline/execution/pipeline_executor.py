from abc import ABC, abstractmethod
from typing import Any
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults


class PipelineExecutor(ABC):
    @abstractmethod
    def execute_pipeline(
        self, pipeline: ParsedPipeline, config: InstanceMetaPipelineConfig
    ) -> MetaPipelineResults:
        """Executes the pipeline
        Args:
            pipeline: The parsed pipeline to be executed.
            config: The configuration with which the pipeline is executed.
        Returns:
            The results of the execution"""
