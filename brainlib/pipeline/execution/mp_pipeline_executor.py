from __future__ import annotations
from .pipeline_executor import PipelineExecutor
from .executor_basis import ExecutionNode
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from brainlib.pipeline.profiling.result_acceptor import ResultAcceptor
from brainlib.pipeline.task import ConfigTask
from brainlib.pipeline.execution import (
    ParsedPipeline,
    MetaPipeline,
    InstanceMetaPipelineConfig,
    MetaPipelineResults,
    ExecutorBasis,
    Node,
    InstanceMetaNodeConfig
)
from typing import Dict, Any, Tuple, Optional, List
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
        executor = MPExecutor(pipeline, meta_pipeline, config)
        executor.process_pool = self.process_pool
        executor.execute()
        return executor.meta_pipeline_results


class MPExecutor(ExecutorBasis):
    # TODO: shut ProcessPoolExecutor down once pipeline is done -> needs external command I guess
    process_pool: ProcessPoolExecutor
    processes: List[MPProcess]
    """List of all active processes"""

    def __init__(self):
        self.process_pool = ProcessPoolExecutor()
        self.processes = []

    def get_task(
        self,
        node: Node,
        inputs: Dict[str, Any],
        config: InstanceMetaPipelineConfig,
        config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
    ) -> Any:
        return MPProcess(node, inputs, config, config_node_lookup).submit(self.process_pool)

    def execute_task(
        self,
        tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:

        pass


class MPProcess:
    """Represents a process for the pool."""

    node: Node
    inputs: Dict[str, Any]
    config: InstanceMetaPipelineConfig
    config_node_lookup: Dict[Node, InstanceMetaNodeConfig]

    def __init__(
            self,
            node: Node,
            inputs: Dict[str, Any],
            config: InstanceMetaPipelineConfig,
            config_node_lookup: Dict[Node, InstanceMetaNodeConfig]
    ):
        self.node = node
        if not node.meta_node:
            raise Exception("Failed to execute node. No meta node assigned to node.")
        self.inputs = inputs
        self.config = config
        self.config_node_lookup = config_node_lookup

        task = node.schema.create_task(node, ResultAcceptor(config, node.meta_node))
        if node in config_node_lookup:
            assert isinstance(task, ConfigTask)
            task.config = config_node_lookup[node]

    def submit(self, pool: ProcessPoolExecutor) -> Future:
        return pool.submit(self.task.run, self.inputs)

