from abc import ABC, abstractmethod
from typing import Any
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)


class PipelineExecutor(ABC):
    @abstractmethod
    def execute_pipeline(
        self, pipeline: ParsedPipeline, config: InstanceMetaPipelineConfig
    ) -> Any:
        """Executes the pipeline
        Args:
            pipeline: The parsed pipeline to be executed.
            config: The configuration with which the pipeline is executed."""
