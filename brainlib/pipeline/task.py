from __future__ import annotations

from abc import ABC
from typing import List, Any, Tuple, Dict, Optional, Type
import abc
import brainlib.pipeline.node as pipeline_node
import brainlib.pipeline.node_schema as pipeline_node_schema
from brainlib.pipeline.configuration.instance_meta_node_config import (
    InstanceMetaNodeConfig,
)
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from typing_inspect import is_tuple_type, get_args
from .profiling.result_acceptor import ResultAcceptor


class Task(metaclass=abc.ABCMeta):
    """
    An executable task within the pipeline.
    Regarding the context, at which part of the pipeline this task should be executed, it is always associated to a
    Node. If the task returns a profiling result, it can be passed as return argument of the run method.
    """

    node: pipeline_node.Node
    """The associated Node and therefore the location of the task within the pipeline."""

    def __init__(self, node: pipeline_node.Node):
        """Creates a new Task instance.
        Args:
            node: The node from which the Task is instantiated.
        """
        self.node = node

    @classmethod
    def __subclasshook__(cls, subclass):
        return hasattr(subclass, "run") and callable(subclass.run)

    @abc.abstractmethod
    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        """Method to execute the task.
        Args:
            inputs: The inputs for the task execution.
            result_acceptor: Can be used to add results

        Returns:
            - Dict[str, Any]: The outputs with the output variable identifier as keys from the node above.
            - Optional[str]: The output case.

        Raises:
            - TaskExecutionException depending on users implementation. Offered for easier debugging.
        """
        raise NotImplementedError()


class ConfigTask(Task):
    """Configuration task.
    Distributes the configuration values from the corresponding InstanceMetaNodeConfig."""

    config: InstanceMetaNodeConfig = None
    """The configuration values to be distributed."""

    def __init__(self, node: pipeline_node.Node):
        """Creates a new ConfigTask instance."""
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        """Run method to distribute the configuration values."""
        assert isinstance(self.config, InstanceMetaNodeConfig)
        return self.config.values, None


class TaskExtended(Task, ABC):
    """Abstract Task class, from which a corresponding NodeSchema can be dynamically instantiated."""

    input_variables: Dict[str, Type] = None
    """Input variables of the NodeSchema. Has to be specified in order to call get_node_schema()"""
    output_variables: Dict[Optional[str], Dict[str, Type]] = None
    """Output variables of the NodeSchema. Has to be specified in order to call get_node_schema()"""
    schema_name: Optional[str] = None
    """Schema name of the NodeSchema. If not specified, the class name is used."""

    def __init__(self, node: pipeline_node.Node):
        """Creates a new TaskExtended instance.
        Args:
            node: The corresponding node."""
        super().__init__(node)

    @classmethod
    def get_node_schema(cls) -> pipeline_node_schema.NodeSchema:
        """Dynamically creates a NodeSchema corresponding to this Task.
        Raises:
            InputVariablesNotSpecifiedException: if no input variables are specified.
            OutputVariablesNotSpecifiedException: if no output variables are specified."""
        if cls.input_variables is None:
            raise InputVariablesNotSpecifiedException(
                "Please specify input_variables: List[Dict[str, Type]] as class attribute"
            )
        elif cls.output_variables is None:
            raise OutputVariablesNotSpecifiedException(
                "Please specify output variables: Dict[Optional[str], Dict[str, Type]] as class attribute"
            )
        else:
            return pipeline_node_schema.NodeSchemaFromTask(cls)


class DefaultTask(TaskExtended):
    """Default task which does nothing, and has no Input or OutputAdapters"""

    input_variables = {}
    output_variables = {}
    schema_name = "default"

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        return {}, None


class InputVariablesNotSpecifiedException(Exception):
    """Raised if input variables are not specified but are needed."""


class OutputVariablesNotSpecifiedException(Exception):
    """Raised if input variables are not specified but are needed."""


class RawTask(Task):
    schema: pipeline_node_schema.RawNodeSchema
    """A node_schema to verify inputs and outputs during execution"""

    def __init__(
        self, node: pipeline_node.Node, schema: pipeline_node_schema.RawNodeSchema
    ):
        """Creates a new RawTask

        Args:
            node: The node which is executed
            schema: The NodeSchema which node has
        """
        super().__init__(node)
        self.schema = schema

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        task_input = []
        for input_var in self.schema.input_variables:
            if input_var.identifier not in inputs.keys():
                raise MissingInputException(
                    "For input variable"
                    + input_var.identifier
                    + " no parameter in inputs was found."
                )
            else:
                task_input.append(inputs[input_var.identifier])
        if self.schema.result_acceptor_param is not None:
            task_input[self.schema.result_acceptor_param] = result_acceptor
        outputs = self.schema.task_function(*task_input)
        result = {}
        case = None
        if isinstance(outputs, tuple):
            assert len(outputs) == len(self.schema.output_variables)
            for i, output_var in enumerate(self.schema.output_variables[case]):
                result[output_var.identifier] = outputs[i]
        else:
            result[self.schema.output_variables[case][0].identifier] = outputs
        return result, None


def generate_node_schema(func) -> pipeline_node_schema.NodeSchema:
    """Function decorator to convert a function into a RawNodeSchema.

    If a parameter is of type ResultAcceptor, a ResultAcceptor is automatically injected
    Restrictions:
    - needs to be at top level of file and not nested into any functions or classes

    Args:
        func: The function to be converted.

    Returns:
        A class (RawNodeSchema) which is a subclass of NodeSchema including the function
        the task will carry out.

    Throws:
        DuplicateInjectedResultAcceptorException: If a ResultAcceptor should be injected twice
    """
    input_variable_names: List[str] = func.__code__.co_varnames
    input_annotations: Dict[str, Type] = {}
    output_annotations: Dict[Optional[str], Dict[str, Any]] = {None: {}}
    output_variable_names: List[str] = []
    schema_name = func.__name__
    result_acceptor_param: Optional[str] = None
    for input_variable_name in input_variable_names:
        if input_variable_name not in func.__annotations__:
            input_annotations[input_variable_name] = Any
        else:
            input_type = func.__annotations__[input_variable_name]
            if input_type != ResultAcceptor:
                input_annotations[input_variable_name] = input_type
            else:
                if result_acceptor_param is not None:
                    raise DuplicateInjectedResultAcceptorException()
                else:
                    result_acceptor_param = input_variable_name

    if "return" not in func.__annotations__:
        output_annotations[None]["return_0"] = Any
        output_variable_names.append("return_0")
    else:
        if is_tuple_type(func.__annotations__["return"]):
            for i in range(len(get_args(func.__annotations__["return"]))):
                key = "return_" + str(i)
                output_variable_names.append(key)
                output_annotations[None][key] = get_args(
                    func.__annotations__["return"]
                )[i]
        else:
            output_annotations[None]["return_0"] = func.__annotations__["return"]
            output_variable_names.append("return_0")

    return pipeline_node_schema.RawNodeSchema(
        schema_name,
        func,
        result_acceptor_param,
        input_variables=input_annotations,
        output_variables=output_annotations,
    )


class MissingInputException(Exception):
    """Raised if an input is missing."""


class TaskExecutionException(Exception):
    """For user to implement in a task function.
    Raise this execution in a task where necessary to stop execution and get a proper failure message on top level."""


class DuplicateInjectedResultAcceptorException(Exception):
    """Raised if a ResultAcceptor should be injected twice"""
