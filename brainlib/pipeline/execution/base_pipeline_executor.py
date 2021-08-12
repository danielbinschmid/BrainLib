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


class BasePipelineExecutor(PipelineExecutor):
    """Pipeline executor which executes a pipeline without parallelization."""

    def __init__(self):
        """Creates a BasePipelineExecutor instance."""

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        """Executes the pipeline via the BaseExecutor.

        Args:
            pipeline: The parsed pipeline to be executed.
            config: The configuration with which the pipeline is executed.
            meta_pipeline: The meta pipeline of the pipeline.
        Returns:
            The results of the execution"""
        executor = BaseExecutor(pipeline, meta_pipeline, config)
        executor.execute()
        return executor.meta_pipeline_results


class BaseExecutor(ExecutorBasis):
    def execute_task(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        """Executes"""
        task = list(tasks_to_execute.keys())[0]
        output, case, profiling_results = task.run()
        return task, output, case, profiling_results

    def get_task(self, task: Task, inputs: Dict[str, Any]) -> Any:
        return TaskRun(task, inputs)


class TaskRun:
    task: Task
    inputs: Dict[str, Any]

    def __init__(self, task: Task, inputs: Dict[str, Any]):
        self.task = task
        self.inputs = inputs

    def run(self) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        output, case, profiling_results = self.task.run(self.inputs)
        return output, case, profiling_results
