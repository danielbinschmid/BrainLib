from __future__ import annotations
from typing import Any, List, Dict, Optional, Tuple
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
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures import Future


class MultiProcessingExecutor(PipelineExecutor):
    """Pipeline execution using concurrent.futures.ProcessPoolExecutor.

    Parallel executable pipeline parts will be parallelized using multiple process
    on one machine."""

    process_pool: ProcessPoolExecutor
    """The process pool keeping track of all processes"""

    def __init__(self, max_workers: Optional[int] = None):
        self.process_pool = ProcessPoolExecutor(max_workers=max_workers)

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        executor = MPExecutor(pipeline, meta_pipeline, config, self.process_pool)
        executor.execute()
        return executor.meta_pipeline_results


class MPExecutor(ExecutorBasis):
    # TODO: shut ProcessPoolExecutor down once pipeline is done -> needs external command I guess
    process_pool: ProcessPoolExecutor
    processes: List[MPProcess]
    """List of all active processes"""

    def __init__(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        config: InstanceMetaPipelineConfig,
        process_pool: ProcessPoolExecutor,
    ):
        super().__init__(pipeline, meta_pipeline, config)
        self.process_pool = process_pool
        self.processes = []

    def get_task_result(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        finished_task = None
        while finished_task is None:
            for task in tasks_to_execute.keys():
                if task.done():
                    finished_task = task
        output, case, profiling_results = finished_task.result()
        return finished_task, output, case, profiling_results

    def execute_task(self, task: Task, input_parameter: Dict[str, Any]) -> Any:
        return MPProcess(task, input_parameter).submit(self.process_pool)

    def shutdown(self) -> None:
        self.process_pool.shutdown()


class MPProcess:
    """Represents a process for the pool."""

    task: Task
    inputs: Dict[str, Any]

    def __init__(self, task: Task, inputs: Dict[str, Any]):
        self.task = task
        self.inputs = inputs

    def submit(self, pool: ProcessPoolExecutor) -> Future:
        return pool.submit(self.task.run, self.inputs)
