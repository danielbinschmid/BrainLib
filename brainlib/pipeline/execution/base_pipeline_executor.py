from __future__ import annotations
from brainlib.pipeline.task import Task
from typing import Any, List, Dict, Optional, Tuple
from brainlib.pipeline.profiling.result_acceptor import ResultAcceptor
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from brainlib.pipeline.configuration.instance_meta_node_config import (
    InstanceMetaNodeConfig,
)
from brainlib.pipeline.task import ConfigTask
from brainlib.pipeline.profiling.meta_pipeline_results import MetaPipelineResults
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .pipeline_executor import PipelineExecutor
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline import Node
from .executor_basis import ExecutorBasis, ExecutionNode


class BasePipelineExecutor(PipelineExecutor):
    def __init__(self):
        pass

    def execute_pipeline(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        config: InstanceMetaPipelineConfig,
    ) -> MetaPipelineResults:
        executor = BaseExecutor(pipeline, meta_pipeline, config)
        executor.execute()
        return executor.meta_pipeline_results


class BaseExecutor(ExecutorBasis):
    def execute_task(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        task = list(tasks_to_execute.keys())[0]
        output, case, profiling_results = task.run()
        return task, output, case, profiling_results

    def get_task(
        self,
        node: Node,
        inputs: Dict[str, Any],
        config: InstanceMetaPipelineConfig,
        config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
    ) -> Any:
        if node.meta_node is None:
            raise Exception("Failed to execute node. No meta node assigned to node.")
        task = node.schema.create_task(node, ResultAcceptor(config, node.meta_node))
        if node in config_node_lookup:
            assert isinstance(task, ConfigTask)
            task.config = config_node_lookup[node]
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
