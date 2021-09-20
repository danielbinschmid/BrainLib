from __future__ import annotations
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from . import PipelineExecutor, ExecutionFailedException
from .pipeline_execution_status import PipelineExecutionStatus
from brainlib.pipeline.meta_pipeline import MetaPipeline
from typing import Optional, Tuple
from .. import MetaPipelineConfigSet, InstanceMetaPipelineConfig
from concurrent.futures import ThreadPoolExecutor
from ..constraints import ParsedPipeline
import pandas
import itertools
import brainlib
from threading import Lock


class PipelineExecution:
    id: str
    """The id of the Execution"""
    result: Optional[MetaPipelineResults] = None
    """Result of the MetaPipeline execution, if available"""
    status: PipelineExecutionStatus = PipelineExecutionStatus.PENDING
    """Status of the execution, result is only available if SUCCESS"""
    config_set: MetaPipelineConfigSet
    """Config set with which the MetaPipeline was executed"""
    prefixes: bool
    """Provided to MetaPipelineResults.to_pandas_data_frame"""
    failure_message: str = "No Error"
    """In case the execution fails, the message will be stored in here."""
    total_sub_executions: int
    """The total amount of sub executions"""
    finished_sub_executions: int = 0
    """The amount of already finished sub executions"""
    _lock: Lock
    """Lock used to increment the finished_sub_executions count"""

    def __init__(
        self,
        id_: str,
        config_set: MetaPipelineConfigSet,
        prefixes: Optional[bool] = False,
    ):
        """Creates a new PipelineExecution

        Does not start the execution on its own

        Args:
            id_: The id of the execution, should be unique across all executions
            config_set: Config with which the MetaPipeline was executed
            prefixes: Provided to MetaPipelineResults.to_pandas_data_frame
        """

        self.id = id_
        self.config_set = config_set
        self.prefixes = prefixes or False
        self.total_sub_executions = len(config_set.create_instances())
        self._lock = Lock()

    @property
    def pipeline(self) -> MetaPipeline:
        """Executed MetaPipeline, same as MetaPipeline associated with config_set"""
        return self.config_set.pipeline

    @property
    def dataframe(self) -> Optional[pandas.DataFrame]:
        """Dataframe created by result if result exists"""
        if self.result is not None:
            return self.result.to_pandas_data_frame(self.prefixes)
        else:
            return None

    def inc_finished_sub_executions(self) -> None:
        """Increments the finished sub executions atomically"""
        with self._lock:
            self.finished_sub_executions += 1


def execute_pipeline(
    executor: PipelineExecutor,
    execution: PipelineExecution,
    parsed_pipeline: ParsedPipeline,
    config: brainlib.Config,
) -> None:
    """Executes a pipeline on a set of configuration instances.

    Args:
        executor: used to execute the pipeline
        execution: PipelineExecution instance associated with this execution,
            should be updated with results and status changes
        parsed_pipeline: parsed version of the pipeline associated with execution
        config: Defines type checking for both pipeline parsing and execution

    Returns:
        int - the number of failed executions
        List[MetaPipelineResults] - the results from the successfully executed executions

    Raises:
        InvalidPipelineException: if the pipeline has typing or constraint errors
    """

    if (
        len(parsed_pipeline.typing_errors) > 0
        or len(parsed_pipeline.constraint_errors) > 0
    ):
        raise InvalidPipelineException()

    execution.status = PipelineExecutionStatus.INITIALIZING
    meta_pipeline_config_set = execution.config_set
    instance_configs = meta_pipeline_config_set.create_instances()
    pool = ThreadPoolExecutor()

    assert all(
        instance_config.pipeline == meta_pipeline_config_set.pipeline
        for instance_config in instance_configs
    )
    execution.status = PipelineExecutionStatus.RUNNING
    try:
        results = list(
            pool.map(
                lambda args: _execute_pipeline_on_instance(*args),
                (
                    (executor, execution, parsed_pipeline, instance_config, config)
                    for instance_config in instance_configs
                ),
            )
        )
        has_failures = any(has_failure for has_failure, _ in results)
        execution.status = (
            PipelineExecutionStatus.FAILED
            if has_failures
            else PipelineExecutionStatus.SUCCESS
        )
        result_mappings = [result.results for _, result in results]
        execution_result = MetaPipelineResults(
            meta_pipeline_config_set.pipeline,
            list(itertools.chain(*result_mappings)),
            config.profiling_type_checking,
            config.profiling_interfere_types,
        )
        execution.result = execution_result
    except ExecutionFailedException as e:
        execution.failure_message = e
        execution.status = PipelineExecutionStatus.FAILED


def _execute_pipeline_on_instance(
    executor: PipelineExecutor,
    execution: PipelineExecution,
    parsed_pipeline: ParsedPipeline,
    instance_config: InstanceMetaPipelineConfig,
    config: brainlib.Config,
) -> Tuple[bool, MetaPipelineResults]:
    """Executes a ParsesPipeline with a specified executor

    Args:
        executor: The PipelineExecutor used to execute the pipeline
        execution: The executed PipelineExecution, passed to increment the finished
            sub executions counter
        parsed_pipeline: parsed version of the pipeline, must not have any errors
        instance_config: config parameters used to execute the pipeline
        config: Defines profiling type checking and interference

    Returns:
        First result defines if the execution has errors, second parameter
        contains execution results
    """

    execution_result = executor.execute_pipeline(
        parsed_pipeline, instance_config.pipeline, instance_config, config
    )
    execution.inc_finished_sub_executions()
    return False, execution_result


class InvalidPipelineException(Exception):
    """The pipeline has typing or constraint errors and therefore cannot be executed"""
