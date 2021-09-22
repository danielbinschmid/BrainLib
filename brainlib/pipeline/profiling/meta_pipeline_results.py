from __future__ import annotations
from typing import List, Dict, Optional, Type, Any, Tuple, Iterable
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
from .key_result_mapping import KeyResultMapping
import pandas as pd
import typing_utils
from .result_entry import ResultEntry
import itertools
from collections import defaultdict


class MetaPipelineResults:
    """Collects profiling results for a pipeline.

    Each key/metric has exactly one value type. To export the results into an
    interpretable data format, the method to_data_frame can be used.

    Also Ensures, that each row in the dataframe / list entry has following uniform scheme:
    (meta_node, x_1, ..., x_c, y_1, ..., y_l, metric_1, metric_2, ...)
    where x_1, ..., x_c are all ConfigParams from the MetaPipelineConfigSchema with c as the number of ConfigParams,
    y_1, ..., y_l are all local keys ever used in each collected profiling result with l as the number of
    local keys, where metric_1, metric_2, ... are the metrics of the profiling result
    and meta_node is the identifier of the meta node.
    """

    pipeline: pipeline_meta_pipeline.MetaPipeline
    """The associated pipeline."""
    results: List[KeyResultMapping]
    """This attribute contains the collected results."""
    types: Dict[str, Type]
    """Maps a metric identifier to exactly one metric type."""
    prefix_identifier_lookup: Dict[str, str]
    """Lookup for names with prefix identifiers"""
    _type_checking: bool
    """If true, type checking on the profiling results of the pipeline is performed"""
    _interfere_types: bool
    """If True, profiling types are interfered, otherwise Any is used"""

    def __init__(
        self,
        pipeline: pipeline_meta_pipeline.MetaPipeline,
        results: List[KeyResultMapping],
        type_checking: bool,
        interfere_types: bool,
    ):
        """Creates a new MetaPipelineResult instance.

        Args:
            pipeline: The associated meta pipeline.
            results: The collected profiling results. Defaults to an empty list.
            type_checking: If true, type checking on the profiling results of the pipeline is performed
            interfere_types: If True, profiling types are interfered, otherwise Any is used
        """
        self.pipeline = pipeline
        self.results = results
        self._type_checking = type_checking
        self._interfere_types = interfere_types
        self.types = {}
        self.prefix_identifier_lookup = {}
        self._init_types()

    def _init_types(self) -> None:
        """Initializes self.types"""

        for result in self.results:
            for key in result.keys:
                self._update_type(key)
        for result in self.results:
            if result.result.identifier in self.types:
                raise KeyResultIdentifierConflictException(
                    f"The identifier {result.result.identifier} "
                    + f"is both used for a key and a result"
                )
        for result in self.results:
            self._update_type(result.result)

    def _update_type(self, result_entry: ResultEntry) -> None:
        """Updates the type of an identifier based on a ResultEntry

        Args:
            result_entry: The ResultEntry containing both value and identifier
        """
        identifier = result_entry.identifier
        if result_entry.identifier not in self.types:
            if result_entry.var_type is not None:
                self.types[identifier] = result_entry.var_type
            elif self._interfere_types:
                self.types[identifier] = type(result_entry.value)
            else:
                self.types[identifier] = Any
            self.prefix_identifier_lookup[identifier] = result_entry.full_identifier(
                True
            )
        if self._type_checking:
            if not typing_utils.issubtype(
                result_entry.var_type or type(result_entry.value),
                self.types[identifier],
            ):
                raise WrongTypeException(
                    f"Key or result {identifier} with type {type(result_entry.value)} "
                    + f"does not have expected type {self.types[identifier]}"
                )

    def to_list(self, prefixes: bool = False) -> List[Dict[str, Optional[Any]]]:
        """Converts the collected results to a List of dicts.

        Args:
            prefixes: Whether key identifier prefixes should be used.

        Returns:
            A list with an entry for each row in the dataframe. Each dict has the same keys
            and also the same order of keys.
        """

        environment = _KeyEnvironment()
        for result in self.results:
            environment.add_result(result)
        return list(
            environment.get_results(
                [],
                {
                    identifier
                    if not prefixes
                    else self.prefix_identifier_lookup[identifier]: None
                    for identifier in self.types
                },
                prefixes,
            )
        )

    def to_pandas_data_frame(self, prefixes: bool = False) -> pd.DataFrame:
        """Converts the collected results to a pandas data frame.

        Args:
            prefixes: Whether key identifier prefixes should be used.

        Returns: A pandas data frame containing the collected profiling results."""
        dictionary = self.to_list(prefixes=prefixes)
        data_frame = pd.DataFrame(data=dictionary)
        return data_frame


class WrongTypeException(Exception):
    """Raised if a profiling result is passed with the wrong metric or wrong key."""


class KeyResultIdentifierConflictException(Exception):
    """Raised if an identifier is used for both a key and a result"""


class _KeyEnvironment:
    """Helper class to add results to nested keys"""

    results: List[ResultEntry]
    """Results with this key environment"""
    sub_keys: Dict[str, List[Tuple[ResultEntry, _KeyEnvironment]]]
    """Map which sub_keys for each key identifier.
    Uses a Tuple with ResultEntry, environment because key value may not be Hashable"""

    def __init__(self):
        """Creates a new _KeyEnvironment"""

        self.results = []
        self.sub_keys = defaultdict(list)

    def add_result(self, key_result_mapping: KeyResultMapping) -> None:
        """Adds a result

        Args:
            key_result_mapping: The result with the associated keys
        """

        self._add_result_internal(
            sorted(key_result_mapping.keys, key=lambda entry: entry.identifier),
            key_result_mapping.result,
        )

    def _add_result_internal(
        self, keys: List[ResultEntry], result: ResultEntry
    ) -> None:
        """Adds a result with a List of keys

        Args:
            keys: The List of keys under which the result is added, must be alphabetically sorted
            result: The result to add
        """

        if len(keys) == 0:
            self.results.append(result)
        else:
            key = keys[0]
            sub_environment = None
            for entry, environment in self.sub_keys[key.identifier]:
                if key.value == entry.value:
                    sub_environment = environment
                    break
            if sub_environment is None:
                sub_environment = _KeyEnvironment()
                self.sub_keys[key.identifier].append((key, sub_environment))
            sub_environment._add_result_internal(keys[1:], result)

    def get_results(
        self, keys: List[ResultEntry], default_dict: Dict[str, Any], prefixes: bool
    ) -> Iterable[Dict[str, Any]]:
        """Creates a List with all Results from this and nested environments

        Args:
            keys: The already existing key environment
            default_dict: Used for order of keys and results, and default values for keys and results
            prefixes: Whether key identifier prefixes should be used.

        Returns:
            A list with all results
        """

        sub_results: List[Iterable[Dict[str, Any]]] = []
        for result_entry_list in self.sub_keys.values():
            for result_entry, sub_environment in result_entry_list:
                sub_results.append(
                    sub_environment.get_results(
                        keys + [result_entry], default_dict, prefixes
                    )
                )
        return itertools.chain(
            [
                {
                    **default_dict,
                    **{key.full_identifier(prefixes): key.value for key in keys},
                    **{
                        result.full_identifier(prefixes): result.value
                        for result in self.results
                    },
                }
            ]
            if len(self.results) > 0
            else [],
            *sub_results,
        )
