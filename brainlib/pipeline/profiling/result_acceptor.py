from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Union, Any, List, Optional
from .param import Param
from .result_entry import ResultEntry
from .key_result_mapping import KeyResultMapping


class ResultAcceptor(ABC):
    """Used to simplify collecting KeyResultMappings"""

    @abstractmethod
    def with_key(self, **keys: Union[Any, Param]) -> ResultAcceptor:
        """Creates a ResultAcceptor which adds results with the specified keys

        If this ResultAcceptor already has keys, the already existing keys are prepended

        Args:
            keys: A list of keys to add. If a Param is provided, static typing is used.
                Otherwise the type is inferred

        Returns:
            A ResultAcceptor which adds all results with the specified keys.
        """

    @abstractmethod
    def add_result(self, **results: Union[Any, Param]) -> None:
        """Adds results to the ResultAcceptor

        Args:
            results: The results to add. If a Param is provided, static typing is used.
                Otherwise the type is inferred
        """


class BaseResultAcceptor(ResultAcceptor):
    """ResultAcceptor which is created by the PipelineExecutor to collect results"""

    results: List[KeyResultMapping]
    """List of results"""

    def __init__(self):
        """Creates a new BaseResultAcceptor"""

        self.results = []

    def add_key_result_mapping(self, key_result_mapping: KeyResultMapping) -> None:
        """Adds a KeyResultMapping to the internal List

        Args:
            key_result_mapping: The KeyResultMapping to add
        """
        self.results.append(key_result_mapping)

    def with_key(self, **keys: Union[Any, Param]) -> ResultAcceptor:
        return _KeyResultAcceptor(
            [
                _parse_result_entry(key, identifier, "l")
                for identifier, key in keys.items()
            ],
            self,
        )

    def add_result(self, **results: Union[Any, Param]) -> None:
        for identifier, result in results.items():
            self.add_key_result_mapping(
                KeyResultMapping([], _parse_result_entry(result, identifier, None))
            )


class _KeyResultAcceptor(ResultAcceptor):
    """ResultAcceptor which has a list of keys and uses a BaseResultAcceptor to add results"""

    keys: List[ResultEntry]
    """List of keys used when a new KeyResultMapping is created"""
    base_result_acceptor: BaseResultAcceptor
    """ResultAcceptor where results are actually added"""

    def __init__(
        self, keys: List[ResultEntry], base_result_acceptor: BaseResultAcceptor
    ):
        """Creates a ResultAcceptor with a list of keys

        Args:
            keys: Keys added to each result
            base_result_acceptor: Used to add created KeyResultMappings
        """

        self.keys = keys
        self.base_result_acceptor = base_result_acceptor

    def with_key(self, **keys: Union[Any, Param]) -> ResultAcceptor:
        return _KeyResultAcceptor(
            self.keys
            + [
                _parse_result_entry(key, identifier, "l")
                for identifier, key in keys.items()
            ],
            self.base_result_acceptor,
        )

    def add_result(self, **results: Union[Any, Param]) -> None:
        for identifier, result in results.items():
            self.base_result_acceptor.add_key_result_mapping(
                KeyResultMapping(
                    self.keys, _parse_result_entry(result, identifier, None)
                )
            )


def _parse_result_entry(
    entry: Union[Any, Param], identifier: str, prefix: Optional[str]
) -> ResultEntry:
    """Parses a ResultEntry if necessary

    If a Param is provided, static typing is used

    Args:
        entry: The Param or value to parse
        identifier: The identifier for the ResultEntry

    Returns:
        The created ResultEntry
    """

    if isinstance(entry, Param):
        return ResultEntry(identifier, prefix, entry.value, entry.var_type)
    else:
        return ResultEntry(identifier, prefix, entry, None)
