from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from .pipeline_execution_status import PipelineExecutionStatus
from brainlib.pipeline.meta_pipeline import MetaPipeline
from typing import Optional


class PipelineExecution:
    id: str
    result: Optional[MetaPipelineResults]
    status: PipelineExecutionStatus
    pipeline: MetaPipeline

    def __init__(self, identifier: str, result: Optional[MetaPipelineResults]):
        self.id = identifier
        self.result = result
        self.status = PipelineExecutionStatus.PENDING
