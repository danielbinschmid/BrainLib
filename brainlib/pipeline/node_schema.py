from __future__ import annotations
from typing import Dict, List
import abc
import brainlib.pipeline.node as brainlib_node
from typing import Optional
from .variable import Variable
from .profiling.result_acceptor import ResultAcceptor


class NodeSchema(abc.ABC):
    """
    The schema of a Node.

    Defines the interface of a concrete NodeSchema, from which a Node can be created.
    It includes Task creation and which input- and output variables are needed or resulting, respectively.
    Select_cases can be specified for multiple output events.
    """

    output_variables: Dict[str, List[Variable]]
    """The resulting variables after executing the Task corresponding to
            this this NodeSchema. Since a Task can have different outputs depending on the actual execution, output 
            variables are modelled via a dictionary where the keys are the select cases."""
    input_variables: List[Variable]
    """The needed input variables before executing the Task corresponding
            to this NodeSchema."""

    def __init__(
        self,
        output_variables: Optional[Dict[str, List[Variable]]] = [],
        input_variables: Optional[List[Variable]] = {},
    ):
        """Creates a new NodeSchema instance.

        Args:
            output_variables: The resulting output variables. For different select cases different keys are used.
                Defaults to an empty dictionary.
            input_variables: The required input variables of the task."""
        self.input_variables = input_variables
        self.output_variables = output_variables

    @abc.abstractmethod
    def create_task(self, node: brainlib_node.Node, result_acceptor: ResultAcceptor):
        """
        Task creation method.
        A result acceptor is handed over to the Task, which intercepts profiling results from the Task.

        Args:
            node: The node from which the task is created.
            result_acceptor: The result acceptor which intercepts profiling results from the Task.
        """
        pass
