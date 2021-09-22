from __future__ import annotations
from typing import Dict, List, Type, Callable
import abc
import brainlib.pipeline.node as pipeline_node
from typing import Optional
from .variable import Variable
import brainlib.pipeline.task as pipeline_task


class NodeSchema(abc.ABC):
    """
    The schema of a Node.

    Defines the interface of a concrete NodeSchema, from which a Node can be created.
    It includes Task creation and which input- and output variables are needed or resulting, respectively.
    Select_cases can be specified for multiple output events.
    """

    id: str
    """The unique id of the NodeSchema"""

    output_variables: Dict[Optional[str], List[Variable]]
    """The resulting variables after executing the Task corresponding to
            this NodeSchema. Since a Task can have different outputs depending on the actual execution, output 
            variables are modelled via a dictionary where the keys are the select cases."""
    input_variables: List[Variable]
    """The needed input variables before executing the Task corresponding
            to this NodeSchema."""

    def __init__(
        self,
        id_: str,
        output_variables: Optional[Dict[Optional[str], Dict[str, Type]]] = None,
        input_variables: Optional[Dict[str, Type]] = None,
    ):
        """Creates a new NodeSchema instance.

        Args:
            id_: The id of the NodeSchema
            output_variables: The resulting output variables. For different select cases different keys are used.
                Defaults to an empty dictionary.
            input_variables: The required input variables of the task."""
        self.id = id_
        if input_variables is None:
            self.input_variables = []
        else:
            self.input_variables = [
                Variable(key, input_variables[key]) for key in input_variables.keys()
            ]
        if output_variables is None:
            self.output_variables = {}
        else:

            self.output_variables = {
                case: [
                    Variable(key, output_variables[case][key])
                    for key in output_variables[case].keys()
                ]
                for case in output_variables.keys()
            }

        if None not in self.output_variables and len(self.output_variables) > 0:
            raise Exception("output_variables do not include else case")

    @property
    def cases(self) -> List[Optional[str]]:
        """Returns the select cases of the Node."""
        return list(self.output_variables.keys())

    @abc.abstractmethod
    def create_task(self, node: pipeline_node.Node) -> pipeline_task.Task:
        """
        Task creation method.

        Args:
            node: The node from which the task is created.
        """


class ConfigNodeSchema(NodeSchema):
    """NodeSchema for configuration nodes.

    Instantiates a ConfigTask instead of a normal task."""

    def __init__(
        self,
        output_variables: Optional[Dict[Optional[str], Dict[str, Type]]] = None,
        input_variables: Optional[Dict[str, Type]] = None,
    ):
        """Creates a new ConfigNodeSchema instance.

        Args:
            output_variables: The configuration variables.
            input_variables: Should always be None, since a configuration node has no input."""
        super(ConfigNodeSchema, self).__init__("", output_variables, input_variables)

    def create_task(self, node: pipeline_node.Node) -> pipeline_task.ConfigTask:
        """Creates a config task.

        Args:
            node: The associated configuration node.

        Returns: The configuration task.
        """
        return pipeline_task.ConfigTask(node)


class NodeSchemaFromTask(NodeSchema):
    """Is used to dynamically create a NodeSchema from a TaskExtended."""

    task_class: Type[pipeline_task.TaskExtended]
    """The corresponding TaskExtended class"""

    def __init__(self, task_class: Type[pipeline_task.TaskExtended]):
        """Creates a new NodeSchemaFromTask instance.

        The class fields input_variables and output_variables from the associated TaskExtended class are used to
        initialize the node schema.

        Args:
            task_class: The Task class from which the node schema is generated, which implements TaskExtended abstract
                class."""
        super().__init__(
            id_=task_class.schema_name or task_class.__name__,
            output_variables=task_class.output_variables,
            input_variables=task_class.input_variables,
        )
        self.task_class = task_class

    def create_task(self, node: pipeline_node.Node) -> pipeline_task.Task:
        """Creates the Task.

        Args:
            node: The node for which the task is created.

        Returns:
            Corresponding Task instance.

        Raises:
            TaskClassConstructorNotCallableException: if the constructor of the self.task_class class is not callable."""
        if not callable(self.task_class):
            raise TaskClassConstructorNotCallableException(
                "Constructor of self.task_class not callable."
            )
        return self.task_class(node)


default_node_schema = pipeline_task.DefaultTask.get_node_schema()
"""Default NodeSchema with a Task that does nothing, no InputAdapters and no OutputAdapters"""


class RawNodeSchema(NodeSchema):
    """
    NodeSchema created from generate_node_schema_decorator.

    Additionally holds a task_function representing the task to be carried out.
    """

    task_function: Callable
    """Function which is executed on run"""
    result_acceptor_param: Optional[str]
    """Name of the ResulAcceptor param if existing"""

    def __init__(
        self,
        id_: str,
        task_function: Callable,
        result_acceptor_param: Optional[str],
        output_variables: Optional[Dict[Optional[str], Dict[str, Type]]] = None,
        input_variables: Optional[Dict[str, Type]] = None,
    ):
        """Creates a new NodeSchema instance.

        Args:
            id_: The id of the NodeSchema
            task_function: The function that is executed in the task
            result_acceptor_param: Name of the ResulAcceptor param if existing
            output_variables: The resulting output variables. For different select cases different keys are used.
                Defaults to an empty dictionary.
            input_variables: The required input variables of the task.
        """

        super().__init__(id_, output_variables, input_variables)
        self.task_function = task_function
        self.result_acceptor_param = result_acceptor_param

    def create_task(self, node: pipeline_node.Node) -> pipeline_task.Task:
        return pipeline_task.RawTask(node, self)


class TaskClassConstructorNotCallableException(Exception):
    """Raised if the constructor of the task_class class is not callable."""
