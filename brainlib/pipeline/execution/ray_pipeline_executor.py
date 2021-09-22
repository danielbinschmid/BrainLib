from __future__ import annotations
from typing import Any, List, Dict, Optional, Tuple
import ray
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.task import Task
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from brainlib.pipeline.constraints import ParsedPipeline
from .executor_basis import ExecutorBasis, ExecutionNode
from ..profiling.result_acceptor import BaseResultAcceptor
import brainlib


class RayPipelineExecutor(PipelineExecutor):
    """PipelineExecutor which uses ray to execute the Tasks"""

    def __init__(self):
        """Creates a new RayPipelineExecutor and initializes ray"""
        ray.init()

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: brainlib.Config,
    ) -> MetaPipelineResults:
        executor = RayExecutor(pipeline, meta_pipeline, pipeline_config, config)
        return executor.execute()

    @staticmethod
    def shutdown() -> None:
        """Shut down ray.

        Keep in mind that there is only one ray-instance.
        Shutting that down will terminate all pipelines using ray!"""
        ray.shutdown()


class RayExecutor(ExecutorBasis):
    """Executes tasks using ray"""

    def get_task_result(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        finished, _ = ray.wait(list(tasks_to_execute.keys()), num_returns=1)
        output, case, profiling_results = ray.get(finished[0])
        return finished[0], output, case, profiling_results

    def execute_task(self, task: Task, inputs: Dict[str, Any]) -> Any:
        return _execute_task.remote(task, inputs)


@ray.remote
def _execute_task(
    task: Task, inputs: Dict[str, Any]
) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
    """Executes a task

    Can be executed with ray using _execute_task.remote

    Args:
        task: The Task to execute
        inputs: Inputs with which task is executed

    Returns:
        The outputs of the task, the case and a list of results
    """

    # TODO defensive check output
    result_acceptor = BaseResultAcceptor()
    outputs, case = task.run(inputs, result_acceptor)
    return outputs, case, result_acceptor.results
