from __future__ import annotations
from typing import List, Any
import abc
from .node import Node
from .profiling.result_acceptor import ResultAcceptor


class Task(metaclass=abc.ABCMeta):
    """
    An executable task within the pipeline.

    Regarding the context, at which part of the pipeline this task should be executed, it is always associated to a
    Node. If the task returns a profiling result, it should be passed to its ResultAcceptor.
    """

    node: Node
    """The associated Node and therefore the location of the task within the pipeline."""
    result_acceptor: ResultAcceptor
    """Represents the class where profiling results should be passed to."""

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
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
    def run(self, input_properties: List[Any]):
        """Method to execute the task."""
        raise NotImplementedError()
