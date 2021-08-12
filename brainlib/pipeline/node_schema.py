from __future__ import annotations
from typing import Dict, List, Type
import abc
import brainlib.pipeline.node as pipeline_node
from typing import Optional
from .profiling.result_acceptor import ResultAcceptor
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
    def create_task(
        self, node: pipeline_node.Node, result_acceptor: ResultAcceptor
    ) -> pipeline_task.Task:
        """
        Task creation method.
        A result acceptor is handed over to the Task, which intercepts profiling results from the Task.

        Args:
            node: The node from which the task is created.
            result_acceptor: The result acceptor which intercepts profiling results from the Task.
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
            output_variables:
            input_variables:"""
        super(ConfigNodeSchema, self).__init__(output_variables, input_variables)

    def create_task(
        self, node: pipeline_node.Node, result_acceptor: ResultAcceptor
    ) -> pipeline_task.ConfigTask:
        """Creates a config task.

        Args:
            node:
            result_acceptor:

        Returns:
        """
        return pipeline_task.ConfigTask(node, result_acceptor)


class NodeSchemaFromTask(NodeSchema):
    task_class: Type[pipeline_task.TaskExtended]

    def __init__(self, task_class: Type[pipeline_task.TaskExtended]):
        super().__init__(
            output_variables=task_class.output_variables,
            input_variables=task_class.input_variables,
        )
        self.task_class = task_class

    def create_task(
        self, node: pipeline_node.Node, result_acceptor: ResultAcceptor
    ) -> pipeline_task.Task:
        return self.task_class(node, result_acceptor)
