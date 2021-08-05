from __future__ import annotations
from typing import List, Any, Tuple, Dict, Optional
import abc
import brainlib.pipeline.node as brainlib_node
from .profiling.result_acceptor import ResultAcceptor
from brainlib.pipeline.configuration.instance_meta_node_config import (
    InstanceMetaNodeConfig,
)
from brainlib.pipeline.profiling.key_result_mapping import KeyResultMapping


class Task(metaclass=abc.ABCMeta):
    """
    An executable task within the pipeline.

    Regarding the context, at which part of the pipeline this task should be executed, it is always associated to a
    Node. If the task returns a profiling result, it should be passed to its ResultAcceptor.
    """

    node: brainlib_node.Node
    """The associated Node and therefore the location of the task within the pipeline."""
    result_acceptor: ResultAcceptor
    """Represents the class where profiling results should be passed to."""

    def __init__(self, node: brainlib_node.Node, result_acceptor: ResultAcceptor):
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
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        """Method to execute the task."""
        raise NotImplementedError()


class ConfigTask(Task):
    config: InstanceMetaNodeConfig = None

    def __init__(self, node: brainlib_node.Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert isinstance(self.config, InstanceMetaNodeConfig)
        return self.config.values, None, self.result_acceptor.results
