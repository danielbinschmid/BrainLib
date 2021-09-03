from abc import ABC, abstractmethod
from typing import Any, Optional, Dict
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
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        """Executes the pipeline

        Must be thread-safe

        Args:
            pipeline: The parsed pipeline to be executed.
            config: The configuration with which the pipeline is executed.
            meta_pipeline: The meta pipeline of the pipeline.
        Returns:
            The results of the execution
        """
