from __future__ import annotations

import abc
from typing import Any, List, Dict, Optional, Tuple, Set
import ray
from .merge_state import MergeState
from .execution_input import ExecutionInput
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
from brainlib.pipeline.constraints import (
    ParsedPipeline,
    DynamicSplitMarkerStack,
    DynamicSplitMarker,
)
from brainlib.pipeline import (
    Node,
    ConnectionType,
    InputAdapter,
    InputProperty,
    OutputProperty,
)
from collections import defaultdict, deque
import copy
import itertools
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
        pass

    def get_task(
        self,
        node: Node,
        inputs: Dict[str, Any],
        config: InstanceMetaPipelineConfig,
        config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
    ) -> Any:
        pass
