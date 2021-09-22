from __future__ import annotations
from typing import Any, List, Dict, Optional, Tuple, Callable
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.task import Task
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from ..profiling.result_acceptor import BaseResultAcceptor, ResultAcceptor
from brainlib.pipeline.constraints import ParsedPipeline
from .executor_basis import ExecutorBasis, ExecutionNode
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures import Future
import pickle
import cloudpickle


class MultiprocessingPipelineExecutor(PipelineExecutor):
    """Pipeline execution using concurrent.futures.ProcessPoolExecutor.

    Parallel executable pipeline parts will be parallelized using multiple process
    on one machine."""

    process_pool: ProcessPoolExecutor
    """The process pool keeping track of all processes"""
    use_cloudpickle: bool
    """If true, cloudpickle is used to pickle all arguments before passing
    it to the executor. This allows for the usage of lambdas and other otherwise unpicklable objects"""

    def __init__(self, max_workers: Optional[int] = None, use_cloudpickle: bool = True):
        self.process_pool = ProcessPoolExecutor(max_workers=max_workers)
        self.use_cloudpickle = use_cloudpickle

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        executor = MultiprocessingExecutor(
            pipeline,
            meta_pipeline,
            pipeline_config,
            config,
            self.process_pool,
            self.use_cloudpickle,
        )
        return executor.execute()

    def shutdown(self) -> None:
        """Shut down this particular executor.

        Proper shutdown will free resources the process pool used and thus is recommended."""
        self.process_pool.shutdown()


class MultiprocessingExecutor(ExecutorBasis):
    """Executes tasks using concurrent.futures"""

    process_pool: ProcessPoolExecutor
    use_cloudpickle: bool
    """If true, cloudpickle is used to pickle all arguments before passing
    it to the executor. This allows for the usage of lambdas and other otherwise unpicklable objects"""

    def __init__(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: InstanceMetaPipelineConfig,
        process_pool: ProcessPoolExecutor,
        use_cloudpickle: bool,
    ):
        super().__init__(pipeline, meta_pipeline, pipeline_config, config)
        self.process_pool = process_pool
        self.use_cloudpickle = use_cloudpickle

    def get_task_result(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        finished_task = None
        while finished_task is None:
            for task in tasks_to_execute.keys():
                if task.done():
                    finished_task = task
        future_result = finished_task.result()
        result = pickle.loads(future_result) if self.use_cloudpickle else future_result
        output, case, profiling_results = result
        return finished_task, output, case, profiling_results

    def execute_task(self, task: Task, input_parameter: Dict[str, Any]) -> Any:
        if self.use_cloudpickle:
            return self.process_pool.submit(
                unpickle_and_execute,
                cloudpickle.dumps(task.run),
                cloudpickle.dumps(input_parameter),
            )
        else:
            return self.process_pool.submit(_execute_task, task.run, input_parameter)


_TaskRunType = Callable[
    [Dict[str, Any], ResultAcceptor], Tuple[Dict[str, Any], Optional[str]]
]
"""Type of the task.run method"""


def unpickle_and_execute(task_run_function: _TaskRunType, input_parameter: Any) -> Any:
    """Unpickles a function and input_parameters, and executes that function with the provided input_parameters

    Args:
        task_run_function: Cloudpickled version of the function to execute
        input_parameter: The input of the function

    Returns:
        The result of the function
    """
    return cloudpickle.dumps(
        _execute_task(pickle.loads(task_run_function), pickle.loads(input_parameter))
    )


def _execute_task(
    task_run_function: _TaskRunType, inputs: Dict[str, Any]
) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
    """Executes a task.run function

    Args:
        task_run_function: function to execute
        inputs: Inputs with which task is executed

    Returns:
        The outputs of the task, the case and a list of results
    """

    # TODO defensive check output
    result_acceptor = BaseResultAcceptor()
    outputs, case = task_run_function(inputs, result_acceptor)
    return outputs, case, result_acceptor.results
