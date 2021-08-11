from __future__ import annotations

from abc import ABC
from typing import List, Any, Tuple, Dict, Optional, Type
import abc
import brainlib.pipeline.node as pipeline_node
import brainlib.pipeline.node_schema as pipeline_node_schema
from .profiling.result_acceptor import ResultAcceptor
from brainlib.pipeline.configuration.instance_meta_node_config import (
    InstanceMetaNodeConfig,
)
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping
from typing_inspect import is_tuple_type, get_args


class Task(metaclass=abc.ABCMeta):
    """
    An executable task within the pipeline.

    Regarding the context, at which part of the pipeline this task should be executed, it is always associated to a
    Node. If the task returns a profiling result, it should be passed to its ResultAcceptor.
    """

    node: pipeline_node.Node
    """The associated Node and therefore the location of the task within the pipeline."""
    result_acceptor: ResultAcceptor
    """Represents the class where profiling results should be passed to."""

    def __init__(self, node: pipeline_node.Node, result_acceptor: ResultAcceptor):
        """Creates a new Task instance.

        Args:
            node: The node from which the Task is instantiated.
            result_acceptor: The result acceptor which intercepts the profiling results of the task."""
        self.node = node
        self.result_acceptor = result_acceptor

    @classmethod
    def __subclasshook__(cls, subclass):
        return hasattr(subclass, "run") and callable(subclass.run)

    @abc.abstractmethod
    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        """Method to execute the task."""
        raise NotImplementedError()


class ConfigTask(Task):
    config: InstanceMetaNodeConfig = None

    def __init__(self, node: pipeline_node.Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert isinstance(self.config, InstanceMetaNodeConfig)
        return self.config.values, None, self.result_acceptor.results


class TaskExtended(Task, ABC):
    input_variables: Dict[str, Type] = None
    output_variables: Dict[Optional[str], Dict[str, Type]] = None

    def __init__(self, node: pipeline_node.Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    @classmethod
    def get_node_schema(cls) -> pipeline_node_schema.NodeSchema:
        if cls.input_variables is None:
            raise Exception(
                "Please specify input_variables: List[Dict[str, Type]] as class attribute"
            )
        elif cls.output_variables is None:
            raise Exception(
                "Please specify output variables: Dict[Optional[str], Dict[str, Type]] as class attribute"
            )
        else:
            return pipeline_node_schema.NodeSchemaFromTask(cls)


def task_decorator(func):
    """
    Rules:
    - Iterable objects must be annotated
    - No annotation will be handled as Any annotation
    - Every annotation given is interpreted as the type of the variable
    - Using this decorator only one output adapter (the default one) is possible

    Restrictions:
    - only one output adapter with default case is possible
    - no profiling results can be intercepted
    """
    # TODO: resolve restriction that no profiling results can be intercepted by checking last tuple parameter if it
    #  is instance of a list of KeyResultMappings
    input_variable_names: List[str] = func.__code__.co_varnames
    input_annotations: Dict[str, Type] = {}
    output_annotations: Dict[Optional[str], Dict[str, Any]] = {None: {}}
    output_variable_names: List[str] = []
    for input_variable_name in input_variable_names:
        if input_variable_name not in func.__annotations__:
            input_annotations[input_variable_name] = Any
        else:
            input_annotations[input_variable_name] = func.__annotations__[
                input_variable_name
            ]

    if "return" not in func.__annotations__:
        output_annotations[None]["return_0"] = Any
        output_variable_names.append("return_0")
    else:
        if is_tuple_type(func.__annotations__["return"]):
            for i in range(len(get_args(func.__annotations__["return"]))):
                print(i)
                key = "return_" + str(i)
                output_variable_names.append(key)
                output_annotations[None][key] = get_args(
                    func.__annotations__["return"]
                )[i]
        else:
            output_annotations[None]["return_0"] = func.__annotations__["return"]
            output_variable_names.append("return_0")

    class TaskFromFunc(TaskExtended):
        input_variables: Dict[str, Type] = input_annotations
        output_variables: Dict[Optional[str], Dict[str, Any]] = output_annotations
        input_names: List[str] = input_variable_names
        output_names: List[str] = output_variable_names

        def __init__(self, node: pipeline_node.Node, result_acceptor: ResultAcceptor):
            super().__init__(node, result_acceptor)

        def run(
            self, inputs: Dict[str, Any]
        ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
            input_as_list = []
            for input_name in self.input_names:
                if input_name not in inputs:
                    raise Exception(
                        "For input variable "
                        + input_name
                        + " no parameter in input_parameter is found."
                    )
                else:
                    input_as_list.append(inputs[input_name])
            outputs = func(*input_as_list)
            output_dict = {}
            if isinstance(outputs, Tuple):
                assert len(outputs) == len(self.output_names)
                for j in range(len(outputs)):
                    output_dict[self.output_names[j]] = outputs[j]
            else:
                output_dict[self.output_names[0]] = outputs
            return output_dict, None, []

    return TaskFromFunc
