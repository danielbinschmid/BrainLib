from __future__ import annotations
from typing import Any, List, Dict, Optional, Tuple
import ray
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


class RayPipelineExecutor2(PipelineExecutor):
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

    def get_task(
        self,
        node: Node,
        inputs: Dict[str, Any],
        config: InstanceMetaPipelineConfig,
        config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
    ) -> Any:
        return execute_node.remote(node, inputs, config, config_node_lookup)


@ray.remote
def execute_node(
    node: Node,
    inputs: Dict[str, Any],
    config: InstanceMetaPipelineConfig,
    config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
    if node.meta_node is None:
        raise Exception("Failed to execute node. No meta node assigned to node.")
    task = node.schema.create_task(node, ResultAcceptor(config, node.meta_node))
    if node in config_node_lookup:
        assert isinstance(task, ConfigTask)
        task.config = config_node_lookup[node]
    # TODO defensive check output
    return task.run(inputs)
