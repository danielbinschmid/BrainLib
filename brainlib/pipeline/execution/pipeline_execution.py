from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from . import PipelineExecutor
from .pipeline_execution_status import PipelineExecutionStatus
from brainlib.pipeline.meta_pipeline import MetaPipeline
from typing import Optional, Tuple
from .. import MetaPipelineConfigSet, InstanceMetaPipelineConfig
from concurrent.futures import ThreadPoolExecutor

from ..constraints import ParsedPipeline


class PipelineExecution:
    id: str
    result: Optional[MetaPipelineResults] = None
    status: PipelineExecutionStatus = PipelineExecutionStatus.PENDING
    config_set: MetaPipelineConfigSet

    def __init__(self, id_: str, config_set: MetaPipelineConfigSet):
        self.id = id_
        self.config_set = config_set

    @property
    def pipeline(self) -> MetaPipeline:
        return self.config_set.pipeline


def execute_pipeline(
    executor: PipelineExecutor,
    meta_pipeline_config_set: MetaPipelineConfigSet,
) -> None:
    """Executes a pipeline on a set of configuration instances.

    Returns:
        int - the number of failed executions
        List[MetaPipelineResults] - the results from the successfully executed executions
    """
    parsed_pipeline = ParsedPipeline()
    result = MetaPipelineResults(meta_pipeline_config_set.pipeline, [])
    config_instances = meta_pipeline_config_set.create_instances()
    has_failures = False
    executor = ThreadPoolExecutor()

    assert all(config_instance.pipeline == meta_pipeline_config_set.pipeline for config_instance in config_instances)
    results = executor.map(lambda args: execute_pipeline_on_instance(*args), (executor, ))

def execute_pipeline_on_instance(
    executor: PipelineExecutor,
    parsed_pipeline: ParsedPipeline,
    instance_config: InstanceMetaPipelineConfig,
) -> Tuple[bool, MetaPipelineResults]:
    pass