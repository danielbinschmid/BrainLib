from __future__ import annotations

import abc
from typing import Any, List, Dict, Optional, Tuple, Set
from .merge_state import MergeState
from .execution_input import ExecutionInput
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
    Task,
    Connection,
    KeyGenerator,
)
import brainlib
from collections import defaultdict, deque
import copy
import itertools


class ExecutorBasis(abc.ABC):
    """Executes a pipeline with Ray assistance."""

    _tasks: Dict[Any, ExecutionNode]
    """The tasks to be executed"""
    _pipeline: ParsedPipeline
    """Pipeline after parsing"""
    _meta_pipeline: MetaPipeline
    """MetaPipeline associated with pipeline"""
    _pipeline_config: InstanceMetaPipelineConfig
    """The configuration of the pipeline."""
    config_node_lookup: Dict[Node, InstanceMetaNodeConfig]
    """Maps each configuration node to its configuration values."""
    _key_generator: KeyGenerator
    """KeyGenerator used to map local to global keys"""
    _config: brainlib.Config

    def __init__(
        self,
        pipeline: ParsedPipeline,
        meta_pipeline: MetaPipeline,
        pipeline_config: InstanceMetaPipelineConfig,
        config: brainlib.Config,
    ):
        """Creates an ExecutorBasis with a given parsed pipeline.

        By initialization, the dictionary of tasks to be executed
        defaults to an empty Dict.

        Args:
            pipeline: Parsed MetaPipeline to execute, must be linked to the same pipeline
                as config
            meta_pipeline: pipeline before parsing
            pipeline_config: Config which defines the outputs for all config nodes
            config: Defines profiling type interference and checks
        """
        self._tasks = {}
        self._pipeline = pipeline
        self._pipeline_config = pipeline_config
        self._config = config
        self.config_node_lookup = {
            instance_meta_node_config.meta_node.config_node: instance_meta_node_config
            for instance_meta_node_config in pipeline_config.node_configs
        }
        self._meta_pipeline = meta_pipeline
        self._key_generator = KeyGenerator(pipeline_config)

    @abc.abstractmethod
    def execute_task(self, task: Task, input_parameter: Dict[str, Any]) -> Any:
        """Creates a new execution instance associated with task

        May also start the execution

        Args:
            task: The Task to execute
            input_parameter: Inputs with which the task is executed

        Returns:
            The Task execution instance, later provided to get_task_result
        """
        raise NotImplementedError()

    @abc.abstractmethod
    def get_task_result(
        self, tasks_to_execute: Dict[Any, ExecutionNode]
    ) -> Tuple[Any, Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        """Gets a result from a task execution

        Gets a list of task execution instances, which are executing or should
        be executed (depending on the implementation), and gets the results of
        one execution instance and returns these results

        Args:
            tasks_to_execute: List of task execution instances, which are
                already executing, or should be executed.

        Returns:
            A tuple with the following components:
            Any: key of tasks_to_execute dict of the task executed.
            Dict[str, Any]: The output of the task
            Optional[str]: The output case
            List[KeyResultMapping]
        """
        raise NotImplementedError()

    def get_task_internal(
        self,
        node: Node,
        inputs: Dict[str, Any],
        config_node_lookup: Dict[Node, InstanceMetaNodeConfig],
    ) -> Any:
        """Creates a task and calls abstract method self.get_task.

        Args:
            node: Node of the task to be executed.
            inputs: The inputs of the task to be executed.
            config_node_lookup: Look-up to check if the associated node is a configuration node."""
        task = node.schema.create_task(node)
        if node in config_node_lookup:
            assert isinstance(task, ConfigTask)
            task.config = config_node_lookup[node]
        return self.execute_task(task, inputs)

    def execute(self) -> MetaPipelineResults:
        """Executes the given parsed pipeline

        Schedules tasks for executable nodes until no
        new nodes can be executed. A node can be executed when
        all its inputs are available. Execution is finished,
        when no more nodes to execute are available.

        Returns:
            The generated results
        """
        if len(self._pipeline.constraint_errors) != 0:
            print(self._pipeline.constraint_errors[0])
        if len(self._pipeline.typing_errors) != 0:
            print(self._pipeline.typing_errors[0])
        assert (
            len(self._pipeline.typing_errors) == 0
            and len(self._pipeline.constraint_errors) == 0
        ), f"Pipeline has errors"
        execution = _PipelineExecution(
            self._pipeline, DynamicSplitMarkerStack(), None, None, None, self
        )
        for start_node in self._pipeline.start_nodes:
            execution_node = execution.nodes[start_node.node]
            task = execution_node.execute_if_possible(None)
            self._tasks[task] = execution_node

        global_key_result_mappings: List[KeyResultMapping] = []
        while len(self._tasks) > 0:
            executed_task, output, case, profiling_results = self.get_task_result(
                self._tasks
            )
            exec_node = self._tasks.pop(executed_task)
            for profiling_result in profiling_results:
                meta_node = self._pipeline.nodes[exec_node.node].meta_node
                assert meta_node is not None
                global_key_result_mappings.append(
                    self._key_generator.to_global_mapping(profiling_result, meta_node)
                )
            result = output, case
            self._tasks = {
                **self._tasks,
                **exec_node.pipeline_execution.update_with_result(exec_node, result),
            }
        return MetaPipelineResults(
            self._meta_pipeline,
            global_key_result_mappings,
            self._config.profiling_type_checking,
            self._config.profiling_interfere_types,
        )


class ExecutionNode:
    """Is used to handle the execution of a specific node."""

    node: Node
    """The according Node."""
    pipeline_execution: _PipelineExecution
    """The context of the execution, used to save the results of the execution"""
    _output: Optional[Dict[str, Any]] = None
    """Output of the execution"""
    finished: bool = False
    """Set to true when the node was executed"""
    inputs: Dict[InputAdapter, ExecutionInput]
    """Execution input for (the) input adapter of the Node."""
    _executor: ExecutorBasis
    """The associated executor."""

    def __init__(
        self,
        node: Node,
        pipeline_execution: _PipelineExecution,
        executor: ExecutorBasis,
        inputs: Optional[Dict[InputAdapter, ExecutionInput]] = None,
    ):
        """Creates a new Execution Node instance

        Args:
            node: The Node for which the execution is handled.
            pipeline_execution:
            inputs: The input
            executor: The executor"""
        self.inputs = inputs or {
            adapter: ExecutionInput({}, {}) for adapter in node.input_adapters
        }
        self.node = node
        self.pipeline_execution = pipeline_execution
        self._executor = executor

    def update_with_input(
        self,
        value: Any,
        prop: InputProperty,
        input_count: Optional[int] = None,
        index: Optional[int] = None,
    ) -> None:
        """Add an input value for a specific input property of an input adapter of the according node.

        Args:
            value: The input value to add
            prop: The input property in which the input value is inserted
            input_count: If multiple values for the input property are required, then input_counts represents
                the required number of input values.
            index: If multiple values for the input property are required, then index represents the index"""
        # Get the current input values of an input adapter
        execution_input = self.inputs[prop.adapter]
        if index is not None:
            # Initialize value list for the input property
            if prop.identifier not in execution_input.merge_states:
                execution_input.inputs[prop.identifier] = [None] * input_count
                execution_input.merge_states[prop.identifier] = MergeState(input_count)
            # insert the value
            execution_input.inputs[prop.identifier][index] = value
            execution_input.merge_states[prop.identifier].existing_inputs += 1
        else:
            # In this case, there is no list of values for the input property but only one value.
            execution_input.inputs[prop.identifier] = value

    def execute_if_possible(self, adapter: Optional[InputAdapter]) -> Optional[Any]:
        """Executes the node if possible

        A node can be executed if all its inputs are available

        Args:
            adapter: The InputAdapter which causes the execution,
                None if the Node has no InputAdapters

        Returns:
            The output of the execution, the case and results
        """

        if adapter is not None:
            # Get ExecutionInput instance of adapter
            execution_input = self.inputs[adapter]
            # If for an input property not all required values are collected, return None
            if any(
                state.existing_inputs != state.required_inputs
                for state in execution_input.merge_states.values()
            ):
                return None
            elif any(
                input_variable.identifier not in execution_input.inputs
                for input_variable in self.node.schema.input_variables
            ):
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

                return self._executor.get_task_internal(
                    self.node,
                    task_inputs,
                    self._executor.config_node_lookup,
                )
        else:
            return self._executor.get_task_internal(
                self.node, {}, self._executor.config_node_lookup
            )

    def copy(self, new_pipeline_execution: _PipelineExecution) -> ExecutionNode:
        """Copies an ExecutionNode

        Creates a copy of this ExecutionNode with a new context.
        Can be used to transfer an ExecutionNode to a new subcontext.
        The returned ExecutionNode is independent of the original
        ExecutionNode

        Args:
            new_pipeline_execution: The new context

        Returns:
            An independent copy of this ExecutionNode
        """

        return ExecutionNode(
            self.node,
            new_pipeline_execution,
            self._executor,
            {
                adapter: copy.deepcopy(execution_input)
                for adapter, execution_input in self.inputs.items()
            },
        )


class _PipelineExecution:
    """Execution context

    Handles the inputs and results of a list of ExecutionNodes
    """

    nodes: Dict[Node, ExecutionNode]
    """A list of nodes which can be executed in this context"""
    _sub_nodes: Dict[Node, ExecutionNode]
    """Nodes which alredy have input, but require further splits
    Are later copied into sub PiplineExecutions"""
    _super_execution: Optional[_PipelineExecution]
    """The execution context which contains this PipelineExecution"""
    _index: Optional[int]
    """If there is a super_execution, the index of this PipelineExcution
    in the super execution"""
    _split_count: Optional[int]
    """If there is a super_execution, the total amount of subexections"""
    _sub_executions: defaultdict[Node, List[_PipelineExecution]]
    """Sub executions that were created by dynamic splits"""
    pipeline: ParsedPipeline
    """ParsedPipeline which is executed"""
    _dynamic_split_marker_stack: DynamicSplitMarkerStack
    """The split state of this execution context"""
    executor: ExecutorBasis
    """Associated ExecutorBasis"""

    def __init__(
        self,
        pipeline: ParsedPipeline,
        dynamic_split_marker_stack: DynamicSplitMarkerStack,
        super_execution: Optional[_PipelineExecution],
        index: Optional[int],
        split_count: Optional[int],
        executor: ExecutorBasis,
    ):
        """Creates a new PipelineExecution

        Is used to execute a part of a pipeline and
        create new sub executions when dynamic splits occur.
        Also creates new ExecutionNodes.

        Args:
            pipeline: The pipeline which is executed
            dynamic_split_marker_stack: The split state of this execution context
            super_execution: if existing, the execution context which contains
                this execution context
            index: if super_execution is not None the index of this subexecution
            split_count: if super_execution is not None the total amount of
                subexecutions
            executor: Associated ExecutorBasis
        """

        self.executor = executor
        self._super_execution = super_execution
        self._index = index
        self._split_count = split_count
        self._sub_executions = defaultdict(lambda: [])
        self.nodes = {}
        self._sub_nodes = {}
        self.pipeline = pipeline
        self._dynamic_split_marker_stack = dynamic_split_marker_stack
        if super_execution is not None:
            for node, execution_node in super_execution._sub_nodes.items():
                parsed_node = pipeline.nodes[node]
                if parsed_node.select_split_state.dynamic_split_marker_stack.is_sub(
                    dynamic_split_marker_stack
                ):
                    if (
                        parsed_node.select_split_state.dynamic_split_marker_stack
                        == dynamic_split_marker_stack
                    ):
                        self.nodes[parsed_node.node] = execution_node.copy(self)
                    else:
                        self._sub_nodes[parsed_node.node] = execution_node.copy(self)
        else:
            for parsed_node in pipeline.nodes.values():
                if parsed_node.select_split_state.dynamic_split_marker_stack.is_sub(
                    dynamic_split_marker_stack
                ):
                    if (
                        parsed_node.select_split_state.dynamic_split_marker_stack
                        == dynamic_split_marker_stack
                    ):
                        self.nodes[parsed_node.node] = ExecutionNode(
                            parsed_node.node, self, self.executor
                        )
                    else:
                        self._sub_nodes[parsed_node.node] = ExecutionNode(
                            parsed_node.node, self, self.executor
                        )

    def update_with_result(
        self,
        execution_node: ExecutionNode,
        result: Tuple[Dict[str, Any], Optional[str]],
    ) -> Dict[Any, ExecutionNode]:
        """Updates ExecutionNode inputs with results

        Evaluates, which Tasks can be executed next based on
        obtained results from an execution node.
        Creates new subexecutions if necessary, and updates
        super_execution if necessary.

        Args:
            execution_node: The execution node from which the results comes from.
            result: The obtained result with an optional select case.

        Returns:
            Dictionary with ExecutionNodes as values which can be executed next."""

        results, case = result
        execution_node._output = results
        node = execution_node.node
        tasks: Dict[Any, ExecutionNode] = {}
        if len(node.output_adapters) > 0:
            output_adapter = node.output_adapters[case]
            new_sub_executions: Dict[str, List[_PipelineExecution]] = {}
            for connection in output_adapter.connections:
                if connection.connection_type == ConnectionType.NO_SPLIT:
                    self._update_with_result_no_split(connection, results, tasks)
                elif connection.connection_type == ConnectionType.MERGE:
                    self._update_with_result_merge(connection, results, tasks)
                else:
                    self._update_with_result_split(
                        connection, new_sub_executions, node, results, tasks
                    )
        return tasks

    def _update_with_result_split(
        self,
        connection: Connection,
        new_sub_executions: Dict[str, List[_PipelineExecution]],
        node: Node,
        results: Dict[str, Any],
        tasks: Dict[Any, ExecutionNode],
    ) -> None:
        """Updates a connection with results, in case of no split/merge

        Creates new sub executions if necessary

        Args:
            connection: The connection which is updated
            new_sub_executions: A dict with new sub executions, used to register new sub executions
            node: The Node which was executed
            results: The results of the execution, used to update the foreign node of connection
            tasks:
        """

        foreign_node = connection.input_property.adapter.node
        iterable_value = list(results[connection.output_property.identifier])
        if connection.output_property.identifier not in new_sub_executions:
            new_dynamic_split_marker_stack = copy.copy(self._dynamic_split_marker_stack)
            new_dynamic_split_marker_stack.markers.append(
                DynamicSplitMarker(connection.output_property)
            )
            new_sub_executions[connection.output_property.identifier] = [
                _PipelineExecution(
                    self.pipeline,
                    new_dynamic_split_marker_stack,
                    self,
                    idx,
                    len(iterable_value),
                    self.executor,
                )
                for idx in range(len(iterable_value))
            ]
            self._sub_executions[node] += new_sub_executions[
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

    def _update_with_result_merge(
        self,
        connection: Connection,
        results: Dict[str, Any],
        tasks: Dict[Any, ExecutionNode],
    ):
        """Updates a connection with results, in case of a split

        Args:
            connection: The connection which is updated
            results: The results of the execution, used to update the foreign node of connection
            tasks:
        """

        foreign_node = connection.input_property.adapter.node
        foreign_execution_nodes = self._super_execution._find_execution_nodes_recursive(
            foreign_node
        )
        for foreign_execution_node in foreign_execution_nodes:
            foreign_execution_node.update_with_input(
                results[connection.output_property.identifier],
                connection.input_property,
                self._split_count,
                self._index,
            )
            task = foreign_execution_node.execute_if_possible(
                connection.input_property.adapter
            )
            if task is not None:
                tasks[task] = foreign_execution_node
        if len(foreign_execution_nodes) == 0:
            sub_execution_nodes = self._super_execution._find_sub_nodes_recursive(
                foreign_node
            )
            for sub_execution_node in sub_execution_nodes:
                sub_execution_node.update_with_input(
                    results[connection.output_property.identifier],
                    connection.input_property,
                )

    def _update_with_result_no_split(
        self,
        connection: Connection,
        results: Dict[str, Any],
        tasks: Dict[Any, ExecutionNode],
    ):
        """Updates a connection with results, in case of a merge

        Args:
            connection: The connection which is updated
            results: The results of the execution, used to update the foreign node of connection
            tasks:
        """

        foreign_node = connection.input_property.adapter.node
        foreign_execution_nodes = self._find_execution_nodes_recursive(foreign_node)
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
            sub_execution_nodes = self._find_sub_nodes_recursive(foreign_node)
            for sub_execution_node in sub_execution_nodes:
                sub_execution_node.update_with_input(
                    results[connection.output_property.identifier],
                    connection.input_property,
                )

    def _find_execution_nodes_recursive(self, node: Node) -> List[ExecutionNode]:
        """Finds ExecutionNodes associated with node

        Finds all ExecutionNodes that are associated with node.
        If node has the same split state, ExecutionNodes from
        this execution context are returned. Otherwise
        subexecutions are queried for execution nodes.

        Args:
            node: The Node to search for associated ExecutionNodes

        Returns:
            All associated ExecutionNodes or an empty list
        """

        if node in self.nodes:
            return [self.nodes[node]]
        else:
            for sub_executions in self._sub_executions.values():
                sub_nodes = list(
                    itertools.chain.from_iterable(
                        sub_execution._find_execution_nodes_recursive(node)
                        for sub_execution in sub_executions
                    )
                )
                if len(sub_nodes) > 0:
                    return sub_nodes
            return []

    def _find_sub_nodes_recursive(self, node: Node) -> List[ExecutionNode]:
        """Finds ExecutionNodes in sub_nodes associated with node

        Finds all ExecutionNodes that are associated with node.
        If node has the same split state, sub_nodes from
        this execution context are returned. Otherwise
        subexecutions are queried for execution nodes.
        Typically used if no ExecutionNodes were found in nodes,
        therefore final split state was not reached yet.

        Args:
            node: The Node to search for associated ExecutionNodes

        Returns:
            All associated ExecutionNodes or an empty list
        """

        if node in self._sub_nodes:
            return [self._sub_nodes[node]]
        else:
            for sub_executions in self._sub_executions.values():
                sub_nodes = list(
                    itertools.chain.from_iterable(
                        sub_execution._find_sub_nodes_recursive(node)
                        for sub_execution in sub_executions
                    )
                )
                if len(sub_nodes) > 0:
                    return sub_nodes
            return []

    def remove_loop_inputs(self, node: Node) -> None:
        """Removes inputs and subexecutions before starting reexecution

        If a secondary InputAdapter is reached, it is necessary to clean
        the execution context before a new execution can start.
        Removes all results which should be newly generated in the loop,
        but leaves results which remain the same (because they were executed
        before the loop)

        Args:
            node: The node which causes the loop
        """

        nodes_to_check: deque[Node] = deque([node])
        visited_nodes: set[Node] = set()
        while len(nodes_to_check) > 0:
            node_to_check = nodes_to_check.pop()
            if node_to_check not in visited_nodes:
                visited_nodes.add(node_to_check)
                execution_node = self.nodes[node_to_check]
                if execution_node.finished:
                    execution_node._output = None
                    execution_node.finished = False
                    self._sub_executions[node_to_check] = []
                    split_properties: Set[OutputProperty] = set()
                    for output_adapter in node_to_check.output_adapters.values():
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
                        for input_property in self._find_split_end_properties(
                            split_property
                        ):
                            nodes_to_check.append(input_property.adapter.node)
                            execution_input = self.nodes[
                                input_property.adapter.node
                            ].inputs[input_property.adapter]
                            execution_input.inputs.pop(input_property.identifier, None)
                            execution_input.merge_states.pop(
                                input_property.identifier, None
                            )

    def _find_split_end_properties(
        self, output_property: OutputProperty
    ) -> Set[InputProperty]:
        """Finds the Properties were a dynamic split ends

        Can be used to skip the part of the pipeline which is in a dynamic
        split context, and therefore executed in a subexecution

        Args:
            output_property: OutputProperty causing the dynamic split

        Returns:
            A set of InputProperties were the dynamic split was merged
        """

        split_marker = DynamicSplitMarker(output_property)
        properties: Set[InputProperty] = set()
        for node in self._sub_nodes.keys():
            parsed_node = self.pipeline.nodes[node]
            dynamic_split_marker_stack = (
                parsed_node.select_split_state.dynamic_split_marker_stack
            )
            if (
                len(dynamic_split_marker_stack.markers) > 0
                and dynamic_split_marker_stack.markers[-1] == split_marker
            ):
                for output_adapter in node.output_adapters.values():
                    for connection in output_adapter.connections:
                        if connection.connection_type == ConnectionType.MERGE:
                            properties.add(connection.input_property)
        return properties
