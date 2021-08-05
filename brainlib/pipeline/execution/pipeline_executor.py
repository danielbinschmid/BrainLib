from abc import ABC, abstractmethod
from typing import Any, Optional, Dict
from brainlib.pipeline.constraints import ParsedPipeline
from brainlib.pipeline.configuration.instance_meta_pipeline_config import (
    InstanceMetaPipelineConfig,
)
from execution_input import ExecutionInput
from brainlib.pipeline import (
    Node,
    InputAdapter
)


class PipelineExecutor(ABC):
    @abstractmethod
    def execute_pipeline(
        self, pipeline: ParsedPipeline, config: InstanceMetaPipelineConfig
    ) -> Any:
        """Executes the pipeline
        Args:
            pipeline: The parsed pipeline to be executed.
            config: The configuration with which the pipeline is executed."""


class BaseExecutionNode:
    """Handles execution of a node during runtime."""

    node: Node
    """The according node."""
    output: Optional[Dict[str, Any]] = None
    """Result from execution"""
    finished: bool = False
    inputs: Dict[InputAdapter, ExecutionInput]

    def __init__(
            self,
            node: Node,
            inputs: Optional[Dict[InputAdapter, ExecutionInput]] = None
    ):
        self.node = node
        self.inputs = inputs or {
            adapter: ExecutionInput({}, {}) for adapter in node.input_adapter
        }

    # TODO execute_if_possible()?


class BaseExecutor(PipelineExecutor):
    """Base class for pipeline executors. """
    # TODO idea is to outsource specific task execution for ray or async-io but prepare rest of pipeline
    # TODO: (Question, Ruben) Where will abstraction level for distributed systems (ray.actor-ish) be

    pipeline: ParsedPipeline
    config: InstanceMetaPipelineConfig

    def __init__(
            self,
            pipeline: ParsedPipeline,
            config: InstanceMetaPipelineConfig
            # TODO: specify how to execute nodes (either on node-side or on task-side
    ):
        self.pipeline = pipeline
        self.config = config

    def execute_pipeline(self):
        """Execute the pipeline with specified technique"""
        for start_node in self.pipeline.start_nodes:
            pass # TODO: continue
