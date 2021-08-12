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
    execution: PipelineExecution,
    parsed_pipeline: ParsedPipeline,
) -> None:
    """Executes a pipeline on a set of configuration instances.

    Returns:
        int - the number of failed executions
        List[MetaPipelineResults] - the results from the successfully executed executions
    """
    if (
        len(parsed_pipeline.typing_errors) > 0
        or len(parsed_pipeline.constraint_errors) > 0
    ):
        raise InvalidPipelineException()

    execution.status = PipelineExecutionStatus.INITIALIZING
    meta_pipeline_config_set = execution.config_set
    execution_result = MetaPipelineResults(meta_pipeline_config_set.pipeline, [])
    instance_configs = meta_pipeline_config_set.create_instances()
    pool = ThreadPoolExecutor()

    assert all(
        instance_config.pipeline == meta_pipeline_config_set.pipeline
        for instance_config in instance_configs
    )
    execution.status = PipelineExecutionStatus.RUNNING
    results = pool.map(
        lambda args: execute_pipeline_on_instance(*args),
        (
            (executor, parsed_pipeline, instance_config)
            for instance_config in instance_configs
        ),
    )
    has_failures = any(has_failure for has_failure, _ in results)
    execution.status = (
        PipelineExecutionStatus.FAILED
        if has_failures
        else PipelineExecutionStatus.SUCCESS
    )
    for _, result in results:
        for key_result_mapping in result.results:
            execution_result.add_key_result_mapping(key_result_mapping)
    execution.result = execution_result.to_pandas_data_frame()


def execute_pipeline_on_instance(
    executor: PipelineExecutor,
    parsed_pipeline: ParsedPipeline,
    instance_config: InstanceMetaPipelineConfig,
) -> Tuple[bool, MetaPipelineResults]:
    # TODO: better error handling
    return True, executor.execute_pipeline(
        parsed_pipeline, instance_config.pipeline, instance_config
    )


class InvalidPipelineException(Exception):
    """The pipeline has typing or constraint errors and therefore cannot be executed"""
