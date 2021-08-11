from __future__ import annotations
from typing import Dict, List
import abc
import brainlib.pipeline.node as brainlib_node
from typing import Optional
from .variable import Variable
from .profiling.result_acceptor import ResultAcceptor
import brainlib.pipeline.task as brainlib_task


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
        output_variables: Optional[Dict[Optional[str], List[Variable]]] = None,
        input_variables: Optional[List[Variable]] = None,
    ):
        """Creates a new NodeSchema instance.

        Args:
            output_variables: The resulting output variables. For different select cases different keys are used.
                Defaults to an empty dictionary.
            input_variables: The required input variables of the task."""
        self.id = id_
        self.input_variables = input_variables or []
        self.output_variables = output_variables or {}
        if None not in self.output_variables and len(self.output_variables) > 0:
            raise Exception("output_variables do not include else case")

    @property
    def cases(self) -> List[Optional[str]]:
        """Returns the select cases of the Node."""
        return list(self.output_variables.keys())

    @abc.abstractmethod
    def create_task(
        self, node: brainlib_node.Node, result_acceptor: ResultAcceptor
    ) -> brainlib_task.Task:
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
        output_variables: Optional[Dict[Optional[str], List[Variable]]] = None,
        input_variables: Optional[List[Variable]] = None,
    ):
        """Creates a new ConfigNodeSchema instance.

        Args:
            output_variables:
            input_variables:"""
        super(ConfigNodeSchema, self).__init__(output_variables, input_variables)

    def create_task(
        self, node: brainlib_node.Node, result_acceptor: ResultAcceptor
    ) -> brainlib_task.ConfigTask:
        """Creates a config task.

        Args:
            node:
            result_acceptor:

        Returns:
        """
        return brainlib_task.ConfigTask(node, result_acceptor)
