from typing import Dict, Optional, Set, Tuple, List
from .pipeline_execution import PipelineExecution
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from .executor_type import ExecutorType, executor_type_to_str
from .ray_pipeline_executor import RayPipelineExecutor
from .base_pipeline_executor import BasePipelineExecutor
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.configuration.meta_pipeline_config_set import (
    MetaPipelineConfigSet,
)
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from .pipeline_execution_status import PipelineExecutionStatus
from brainlib.pipeline.constraints.parsed_pipeline import ParsedPipeline


def to_execution_id(
    pipeline_id: str, executor_type: ExecutorType, config: InstanceMetaPipelineConfig
) -> str:
    return (
        "pipeline:"
        + pipeline_id
        + "_config:"
        + config.generate_id()
        + "_executor:"
        + executor_type_to_str(executor_type)
    )


class Instance:
    pipelines: Dict[str, MetaPipeline]
    pipeline_executions: Dict[str, PipelineExecution]
    executor: Dict[ExecutorType, PipelineExecutor]

    def __init__(self, executor_types: Set[ExecutorType]):
        self.executor = {}
        self.pipelines = {}
        self.pipeline_executions = {}
        for executor_type in executor_types:
            if executor_type == ExecutorType.RAY:
                self.executor[ExecutorType.RAY] = RayPipelineExecutor()
            elif executor_type == ExecutorType.BASIC:
                self.executor[ExecutorType.BASIC] = BasePipelineExecutor()
            else:
                raise NotImplementedError()

    def register_pipeline(self, pipeline: MetaPipeline) -> Optional[str]:
        if pipeline.name_id not in self.pipelines:
            self.pipelines[pipeline.name_id] = pipeline
            return
        else:
            return "pipeline already registered"

    def execute(
        self,
        parsed_pipeline: ParsedPipeline,
        executor_type: ExecutorType,
        pipeline_id: str,
        config: InstanceMetaPipelineConfig,
    ) -> Tuple[PipelineExecutionStatus, Optional[MetaPipelineResults]]:
        """Executes a pipeline on one instance configuration.

        Args:

        Returns:
            - The execution status of the execution, if the execution is already running
            - The collected profiling results in one MetaPipelineResults instance."""
        if executor_type in self.executor:
            execution_id: str = to_execution_id(pipeline_id, executor_type, config)
            if execution_id in self.pipeline_executions:
                # TODO: 05.08 STATE WHAT DO IF SAME EXECUTION ALREADY IS EXECUTING
                return (
                    self.pipeline_executions[execution_id].status,
                    self.pipeline_executions[execution_id].result,
                )
            self.pipeline_executions[execution_id] = PipelineExecution(
                execution_id, result=None
            )
            self.pipeline_executions[
                execution_id
            ].status = PipelineExecutionStatus.RUNNING
            self.pipeline_executions[execution_id].result = self.executor[
                executor_type
            ].execute_pipeline(parsed_pipeline, self.pipelines[pipeline_id], config)
            self.pipeline_executions[
                execution_id
            ].status = PipelineExecutionStatus.SUCCESS
            return (
                self.pipeline_executions[execution_id].status,
                self.pipeline_executions[execution_id].result,
            )
        else:
            raise Exception("No pipeline executor for intended executor type")

    def execute_config_set(
        self,
        parsed_pipeline: ParsedPipeline,
        meta_pipeline_config_set: MetaPipelineConfigSet,
        executor_type: ExecutorType,
    ) -> Tuple[int, List[MetaPipelineResults]]:
        """Executes a pipeline on a set of configuration instances.

        Returns:
            int - the number of failed executions
            List[MetaPipelineResults] - the results from the successfully executed executions
        """
        result_collection = []
        no_success = 0
        config_instances = meta_pipeline_config_set.create_instances()
        if meta_pipeline_config_set.pipeline.name_id not in self.pipelines:
            self.register_pipeline(meta_pipeline_config_set.pipeline)
        for config_instance in config_instances:
            assert (
                config_instance.pipeline.name_id
                == meta_pipeline_config_set.pipeline.name_id
            )
            exec_status, results = self.execute(
                parsed_pipeline,
                executor_type,
                config_instance.pipeline.name_id,
                config_instance,
            )
            if exec_status == PipelineExecutionStatus.SUCCESS:
                result_collection.append(results)
            else:
                no_success += 1
        return no_success, result_collection

    @staticmethod
    def merge_results(
        pipeline: MetaPipeline, results_collection: List[MetaPipelineResults]
    ) -> MetaPipelineResults:
        if any(pipeline != result.pipeline for result in results_collection):
            raise Exception(
                "pipeline of a MetaPipelineResultInstance does not coincide with the pipeline in the argument"
            )
        merge_results = MetaPipelineResults(pipeline, results=[], metrics={})
        for meta_pipeline_results in results_collection:
            for result in meta_pipeline_results.results:
                merge_results.add_key_result_mapping(result)
        return merge_results
