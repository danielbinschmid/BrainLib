from typing import Dict, Optional, Set
from .pipeline_execution import PipelineExecution
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from .executor_type import ExecutorType, executor_type_to_str
from .ray_pipeline_executor import RayPipelineExecutor
from brainlib.pipeline.configuration.instance_meta_pipeline_config import InstanceMetaPipelineConfig
from brainlib.pipeline.configuration.meta_pipeline_config_set import MetaPipelineConfigSet
from .pipeline_execution_status import PipelineExecutionStatus


def to_execution_id(pipeline_id: str, executor_type: ExecutorType, config: InstanceMetaPipelineConfig) -> str:
    return "pipeline:" + pipeline_id + "_config:" \
                                + config.generate_id() + "_executor:" + executor_type_to_str(executor_type)


class Instance:
    pipelines: Dict[str, MetaPipeline]
    pipeline_executions: Dict[str, PipelineExecution]
    executor: Dict[ExecutorType, PipelineExecutor]

    def __init__(self, executor_types: Set[ExecutorType]):
        for executor_type in executor_types:
            if executor_type == ExecutorType.RAY:
                self.executor[ExecutorType.RAY] = RayPipelineExecutor()
            elif executor_type == ExecutorType.BASIC:
                raise NotImplementedError()
            else:
                raise NotImplementedError()

    def register_pipeline(self, pipeline: MetaPipeline) -> Optional[str]:
        if self.pipelines[pipeline.name_id] not in self.pipelines:
            self.pipelines[pipeline.name_id] = pipeline
            return
        else:
            return "pipeline already registered"

    def execute(self, executor_type: ExecutorType, pipeline_id: str, config: InstanceMetaPipelineConfig) -> None:
        if executor_type in self.executor:
            execution_id: str = to_execution_id(pipeline_id, executor_type, config)
            if execution_id in self.pipeline_executions:
                # TODO: 05.08 STATE WHAT DO IF SAME EXECUTION ALREADY IS EXECUTING
            self.pipeline_executions[execution_id] = PipelineExecution(execution_id, result=None)
            self.pipeline_executions[execution_id].status = PipelineExecutionStatus.RUNNING
            self.pipeline_executions[execution_id].result = \
                self.executor[executor_type].execute_pipeline(self.pipelines[pipeline_id], config)
            self.pipeline_executions[execution_id].status = PipelineExecutionStatus.SUCCESS
        else:
            raise Exception("No pipeline executor for intended executor type")

    def execute_config_set(self, meta_pipeline_config_set: MetaPipelineConfigSet, executor_type: ExecutorType):
        config_instances = meta_pipeline_config_set.create_instances()
        if meta_pipeline_config_set.pipeline.name_id not in self.pipelines:
            self.register_pipeline(meta_pipeline_config_set.pipeline)
        for config_instance in config_instances:
            assert config_instance.pipeline.name_id == meta_pipeline_config_set.pipeline.name_id
            self.execute(executor_type, config_instance.pipeline.name_id, config_instance)


