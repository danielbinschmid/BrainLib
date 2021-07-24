from abc import ABC, abstractmethod
from typing import Any
from brainlib.pipeline.constraints import ParsedPipeline


class PipelineExecutor(ABC):
    @abstractmethod
    def execute_pipeline(self, pipeline: ParsedPipeline) -> Any:
        pass
