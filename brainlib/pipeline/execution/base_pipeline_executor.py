from __future__ import annotations
from brainlib.pipeline.task import Task
from typing import Any, List, Dict, Optional, Tuple
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from brainlib.pipeline.constraints import ParsedPipeline
from .executor_basis import ExecutorBasis, ExecutionNode
from ..profiling.result_acceptor import BaseResultAcceptor
import brainlib


class BasePipelineExecutor(PipelineExecutor):
    """Pipeline executor which executes a pipeline without parallelization."""

    def __init__(self):
        """Creates a BasePipelineExecutor instance."""

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: brainlib.Config,
    ) -> MetaPipelineResults:
        """Executes the pipeline via the BaseExecutor.

        Args:
            pipeline: The parsed pipeline to be executed.
            pipeline_config: The configuration with which the pipeline is executed.
            meta_pipeline: The meta pipeline of the pipeline.
            config: Defines profiling type interference and checks
        Returns:
            The results of the execution"""
        executor = BaseExecutor(pipeline, meta_pipeline, pipeline_config, config)
        return executor.execute()


class BaseExecutor(ExecutorBasis):
    """Executor which executes task after task without parallelization"""

    def get_task_result(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        task = list(tasks_to_execute.keys())[0]
        output, case, profiling_results = task.run()
        return task, output, case, profiling_results

    def execute_task(self, task: Task, inputs: Dict[str, Any]) -> Any:
        return TaskRun(task, inputs)


class TaskRun:
    """Wraps a Task and a dict of inputs

    The task is executed with the inputs when run is called
    """

    task: Task
    """Task which is executed when run is called"""
    inputs: Dict[str, Any]
    """Inputs provided to the task on execute"""

    def __init__(self, task: Task, inputs: Dict[str, Any]):
        """Creates a new task run with specified inputs and a task to execute

        The Task is executed as soon as run is called, results are not cached
        by this class.

        Args:
            task: The Task to execute
            inputs: Dictionary with inputs used to execute the task
        """

        self.task = task
        self.inputs = inputs

    def run(self) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        """Executes the task with the specified inputs

        Returns:
            The outputs of the task, the case and a list of results
        """

        result_acceptor = BaseResultAcceptor()
        output, case = self.task.run(self.inputs, result_acceptor)
        return output, case, result_acceptor.results
