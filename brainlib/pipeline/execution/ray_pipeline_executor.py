from __future__ import annotations
from typing import Any, List, Dict, Optional, Tuple, Set
import ray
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
from dataclasses import dataclass
from collections import defaultdict, deque
import copy
import itertools


class RayPipelineExecutor(PipelineExecutor):
    def __init__(self):
        ray.init()

    def execute_pipeline(self, pipeline: ParsedPipeline) -> Any:
        executor = RayExecutor(pipeline)
        executor.execute()
        return


class RayExecutor:
    tasks: Dict[Any, ExecutionNode]
    pipeline: ParsedPipeline

    def __init__(self, pipeline: ParsedPipeline):
        self.tasks = {}
        self.pipeline = pipeline

    def execute(self) -> None:
        execution = PipelineExecution(
            self.pipeline, DynamicSplitMarkerStack(), None, None, None
        )
        for start_node in self.pipeline.start_nodes:
            execution_node = execution.nodes[start_node.node]
            task = execution_node.execute_if_possible(None)
            self.tasks[task] = execution_node
        while len(self.tasks) > 0:
            finished, _ = ray.wait(list(self.tasks.keys()), num_returns=1)
            node = self.tasks.pop(finished[0])
            result = ray.get(finished[0])
            self.tasks = {**self.tasks, **node.pipeline_execution.update_with_result(node, result)}


class ExecutionNode:
    node: Node
    pipeline_execution: PipelineExecution
    output: Optional[Dict[str, Any]] = None
    finished: bool = False
    inputs: Dict[InputAdapter, ExecutionInput]

    def __init__(
        self,
        node: Node,
        pipeline_execution: PipelineExecution,
        inputs: Optional[Dict[InputAdapter, ExecutionInput]] = None,
    ):
        self.inputs = inputs or {
            adapter: ExecutionInput({}, {}) for adapter in node.input_adapter
        }
        self.node = node
        self.pipeline_execution = pipeline_execution

    def update_with_input(
        self,
        value: Any,
        prop: InputProperty,
        input_count: Optional[int] = None,
        index: Optional[int] = None,
    ) -> None:
        execution_input = self.inputs[prop.adapter]
        if index is not None:
            if prop.identifier not in execution_input.merge_states:
                execution_input.inputs[prop.identifier] = [None] * input_count
                execution_input.merge_states[prop.identifier] = MergeState(input_count)
            execution_input.inputs[prop.identifier][index] = value
            execution_input.merge_states[prop.identifier].existing_inputs += 1
        else:
            execution_input.inputs[prop.identifier] = value

    def execute_if_possible(self, adapter: Optional[InputAdapter]) -> Optional[Any]:
        if adapter is not None:
            execution_input = self.inputs[adapter]
            if any(
                state.existing_inputs != state.required_inputs
                for state in execution_input.merge_states.values()
            ):
                return None
            elif len(execution_input.inputs) != len(self.node.schema.input_variables):
                return None
            else:
                self.finished = True
                task_inputs = copy.deepcopy(execution_input.inputs)
                if (
                    adapter
                    != self.pipeline_execution.pipeline.nodes[
                        adapter.node
                    ].primary_input_adapter
                ):
                    self.pipeline_execution.remove_loop_inputs(adapter.node)
                return execute_node.remote(self.node, task_inputs)
        else:
            return execute_node.remote(self.node, {})

    def copy(self, new_pipeline_execution: PipelineExecution) -> ExecutionNode:
        return ExecutionNode(
            self.node,
            new_pipeline_execution,
            {
                adapter: copy.deepcopy(execution_input)
                for adapter, execution_input in self.inputs.items()
            },
        )


class PipelineExecution:
    nodes: Dict[Node, ExecutionNode]
    sub_nodes: Dict[Node, ExecutionNode]
    super_execution: Optional[PipelineExecution]
    index: Optional[int]
    split_count: Optional[int]
    executed_nodes: int = 0
    sub_executions: defaultdict[Node, List[PipelineExecution]]
    pipeline: ParsedPipeline
    dsms: DynamicSplitMarkerStack

    def __init__(
        self,
        pipeline: ParsedPipeline,
        dsms: DynamicSplitMarkerStack,
        super_execution: Optional[PipelineExecution],
        index: Optional[int],
        split_count: Optional[int],
    ):
        self.super_execution = super_execution
        self.index = index
        self.split_count = split_count
        self.sub_executions = defaultdict(lambda: [])
        self.nodes = {}
        self.sub_nodes = {}
        self.pipeline = pipeline
        self.dsms = dsms
        if super_execution is not None:
            for node, execution_node in super_execution.sub_nodes.items():
                parsed_node = pipeline.nodes[node]
                if parsed_node.select_split_state.dynamic_split_marker_stack.is_sub(
                    dsms
                ):
                    if (
                        parsed_node.select_split_state.dynamic_split_marker_stack
                        == dsms
                    ):
                        self.nodes[parsed_node.node] = execution_node.copy(self)
                    else:
                        self.sub_nodes[parsed_node.node] = execution_node.copy(self)
        else:
            for parsed_node in pipeline.nodes.values():
                if parsed_node.select_split_state.dynamic_split_marker_stack.is_sub(
                    dsms
                ):
                    if (
                        parsed_node.select_split_state.dynamic_split_marker_stack
                        == dsms
                    ):
                        self.nodes[parsed_node.node] = ExecutionNode(
                            parsed_node.node, self
                        )
                    else:
                        self.sub_nodes[parsed_node.node] = ExecutionNode(
                            parsed_node.node, self
                        )

    def update_with_result(
        self, execution_node: ExecutionNode, result: Tuple[Dict[str, Any], Optional[str]]
    ) -> Dict[Any, ExecutionNode]:
        results, case = result
        execution_node.output = results
        node = execution_node.node
        tasks: Dict[Any, ExecutionNode] = {}
        if len(node.output_adapter) > 0:
            output_adapter = node.output_adapter[case]
            new_sub_executions: Dict[str, List[PipelineExecution]] = {}
            for connection in output_adapter.connections:
                if connection.connection_type == ConnectionType.NO_SPLIT:
                    foreign_node = connection.input_property.adapter.node
                    foreign_execution_nodes = self.find_execution_nodes_recursive(
                        foreign_node
                    )
                    for foreign_execution_node in foreign_execution_nodes:
                        foreign_execution_node.update_with_input(
                            results[connection.output_property.identifier],
                            connection.input_property,
                        )
                        task = foreign_execution_node.execute_if_possible(
                            connection.input_property.adapter
                        )
                        if task is not None:
                            tasks[task] = foreign_execution_node
                    if len(foreign_execution_nodes) == 0:
                        sub_execution_nodes = self.find_sub_nodes_recursive(foreign_node)
                        for sub_execution_node in sub_execution_nodes:
                            sub_execution_node.update_with_input(
                                results[connection.output_property.identifier],
                                connection.input_property,
                            )
                elif connection.connection_type == ConnectionType.MERGE:
                    foreign_node = connection.input_property.adapter.node
                    foreign_execution_nodes = (
                        self.super_execution.find_execution_nodes_recursive(foreign_node)
                    )
                    for foreign_execution_node in foreign_execution_nodes:
                        foreign_execution_node.update_with_input(
                            results[connection.output_property.identifier],
                            connection.input_property,
                            self.split_count,
                            self.index,
                        )
                        task = foreign_execution_node.execute_if_possible(
                            connection.input_property.adapter
                        )
                        if task is not None:
                            tasks[task] = foreign_execution_node
                    if len(foreign_execution_nodes) == 0:
                        sub_execution_nodes = self.super_execution.find_sub_nodes_recursive(
                            foreign_node
                        )
                        for sub_execution_node in sub_execution_nodes:
                            sub_execution_node.update_with_input(
                                results[connection.output_property.identifier],
                                connection.input_property,
                            )
                else:
                    foreign_node = connection.input_property.adapter.node
                    iterable_value = list(results[connection.output_property.identifier])
                    if connection.output_property.identifier not in new_sub_executions:
                        new_dsms = copy.copy(self.dsms)
                        new_dsms.markers.append(
                            DynamicSplitMarker(connection.output_property)
                        )
                        new_sub_executions[connection.output_property.identifier] = [
                            PipelineExecution(
                                self.pipeline, new_dsms, self, idx, len(iterable_value)
                            )
                            for idx in range(len(iterable_value))
                        ]
                        self.sub_executions[node] += new_sub_executions[
                            connection.output_property.identifier
                        ]
                    executions = new_sub_executions[connection.output_property.identifier]
                    for i in range(len(executions)):
                        foreign_execution_node = executions[i].nodes[foreign_node]
                        foreign_execution_node.update_with_input(
                            iterable_value[i],
                            connection.input_property,
                        )
                        task = foreign_execution_node.execute_if_possible(
                            connection.input_property.adapter
                        )
                        if task is not None:
                            tasks[task] = foreign_execution_node
        return tasks

    def find_execution_nodes_recursive(self, node: Node) -> List[ExecutionNode]:
        if node in self.nodes:
            return [self.nodes[node]]
        else:
            for sub_executions in self.sub_executions.values():
                sub_nodes = list(
                    itertools.chain.from_iterable(
                        sub_execution.find_execution_nodes_recursive(node)
                        for sub_execution in sub_executions
                    )
                )
                if len(sub_nodes) > 0:
                    return sub_nodes
            return []

    def find_sub_nodes_recursive(self, node: Node) -> List[ExecutionNode]:
        if node in self.sub_nodes:
            return [self.sub_nodes[node]]
        else:
            for sub_executions in self.sub_executions.values():
                sub_nodes = list(
                    itertools.chain.from_iterable(
                        sub_execution.find_sub_nodes_recursive(node)
                        for sub_execution in sub_executions
                    )
                )
                if len(sub_nodes) > 0:
                    return sub_nodes
            return []

    def remove_loop_inputs(self, node: Node) -> None:
        nodes_to_check: deque[Node] = deque([node])
        visited_nodes: set[Node] = set()
        while len(nodes_to_check) > 0:
            node_to_check = nodes_to_check.pop()
            if node_to_check not in visited_nodes:
                visited_nodes.add(node_to_check)
                execution_node = self.nodes[node_to_check]
                if execution_node.finished:
                    execution_node.output = None
                    execution_node.finished = False
                    self.sub_executions[node_to_check] = []
                    split_properties: Set[OutputProperty] = set()
                    for output_adapter in node_to_check.output_adapter.values():
                        for connection in output_adapter.connections:
                            if connection.connection_type == ConnectionType.NO_SPLIT:
                                execution_input = self.nodes[
                                    connection.input_property.adapter.node
                                ].inputs[connection.input_property.adapter]
                                execution_input.inputs.pop(
                                    connection.input_property.identifier, None
                                )
                                execution_input.merge_states.pop(
                                    connection.input_property.identifier, None
                                )
                                nodes_to_check.append(
                                    connection.input_property.adapter.node
                                )
                            elif connection.connection_type == ConnectionType.SPLIT:
                                split_properties.add(connection.output_property)
                    for split_property in split_properties:
                        for input_property in self.find_split_end_properties(
                            split_property
                        ):
                            nodes_to_check.append(input_property.adapter.node)
                            execution_input = self.nodes[
                                input_property.adapter.node
                            ].inputs[input_property.adapter]
                            execution_input.inputs.pop(input_property.identifier, None)
                            execution_input.merge_states.pop(input_property.identifier, None)

    def find_split_end_properties(
        self, output_property: OutputProperty
    ) -> Set[InputProperty]:
        split_marker = DynamicSplitMarker(output_property)
        properties: Set[InputProperty] = set()
        for node in self.sub_nodes.keys():
            parsed_node = self.pipeline.nodes[node]
            dsms = parsed_node.select_split_state.dynamic_split_marker_stack
            if len(dsms.markers) > 0 and dsms.markers[-1] == split_marker:
                for output_adapter in node.output_adapter.values():
                    for connection in output_adapter.connections:
                        if connection.connection_type == ConnectionType.MERGE:
                            properties.add(connection.input_property)
        return properties


@dataclass
class MergeState:
    required_inputs: int
    existing_inputs: int = 0


@dataclass
class ExecutionInput:
    inputs: Dict[str, Any]
    merge_states: Dict[str, MergeState]


@ray.remote
def execute_node(node: Node, inputs: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
    # TODO: any support for result acceptor
    task = node.schema.create_task(node, None)
    # TODO defensive check output
    return task.run(inputs)
