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


class RayPipelineExecutor(PipelineExecutor):
    def __init__(self):
        ray.init()

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        executor = RayExecutor(pipeline, meta_pipeline, config)
        executor.execute()
        return executor.meta_pipeline_results


class RayExecutor(ExecutorBasis):
    def execute_task(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        finished, _ = ray.wait(list(tasks_to_execute.keys()), num_returns=1)
        output, case, profiling_results = ray.get(finished[0])
        return finished[0], output, case, profiling_results

    def get_task(self, task: Task, inputs: Dict[str, Any]) -> Any:
        return execute_node.remote(task, inputs)


@ray.remote
def execute_node(
    task: Task, inputs: Dict[str, Any]
) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
    # TODO defensive check output
    return task.run(inputs)
