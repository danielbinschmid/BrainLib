from abc import ABC, abstractmethod
from typing import Any, Optional, Dict
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from execution_input import ExecutionInput
from brainlib.pipeline import (
    Node,
    InputAdapter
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

