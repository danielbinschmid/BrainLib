from __future__ import annotations
from typing import List, Dict, Optional, Type, Any, Tuple
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
from .key_result_mapping import KeyResultMapping
from .key import Key
from collections import OrderedDict
import pandas as pd
import typing_utils


class MetaPipelineResults:
    """
    Collects profiling results for a pipeline.

    Each metric has exactly one value type. To ensure uniformity among one metric, the method add_key_result_mapping
    should be used to add one (well allocated) profiling result to the results. To export the results into an
    interpretable data format, the method to_data_frame can be used.
    """

    pipeline: pipeline_meta_pipeline.MetaPipeline
    """The associated pipeline."""
    results: List[KeyResultMapping]
    """This attribute contains the collected results."""
    metrics: Dict[str, Type]
    """Maps a metric identifier to exactly one metric type."""

    def __init__(
        self,
        pipeline: pipeline_meta_pipeline.MetaPipeline,
        results: List[KeyResultMapping],
        metrics: Optional[Dict[str, Type]] = None,
    ):
        """Creates a new MetaPipelineResult instance.

        Args:
            pipeline: The associated meta pipeline.
            results: The collected profiling results. Defaults to an empty list.
            metrics: The metric types. Each metric has one type."""
        self.pipeline = pipeline
        self.results = results
        if metrics is None:
            self.metrics = {}
        else:
            self.metrics = metrics

    def to_dict(self, prefixes: bool = False) -> OrderedDict[str, List[Optional[Any]]]:
        """Converts the collected results to an ordered dictionary.

        Args:
            prefixes: Whether key identifier prefixes should be used.

        Returns: An ordered dictionary, where each key identifier is used as key with the corresponding key values as
            dictionary values.'"""
        self.results = self.pipeline.key_generator.unify_keys(
            self.results, prefixes=prefixes
        )
        result_dict = OrderedDict()

        # instantiate lists in right order
        for key in self.results[0].keys:
            result_dict[key.identifier] = []
        result_dict["result_value"] = []

        for key_result_mapping in self.results:
            for key in key_result_mapping.keys:
                result_dict[key.identifier].append(key.value)
            result_dict["result_value"].append(key_result_mapping.result.result)
        return result_dict

    def to_pandas_data_frame(self, prefixes: bool = False) -> pd.DataFrame:
        """Converts the collected results to an pandas data frame.

        Args:
            prefixes: Whether key identifier prefixes should be used.

        Returns: A pandas data frame containing the collected profiling results."""
        dictionary = self.to_dict(prefixes=prefixes)
        data_frame = pd.DataFrame(data=dictionary)
        return data_frame

    def add_key_result_mapping(self, key_result: KeyResultMapping) -> None:
        """Checks if the metric type is correct and adds it to metrics.

        Args:
            key_result: The KeyResultMapping to be added.

        Raises:
            WrongMetricTypeException: if the metric type is wrong."""
        # check if metric already exist
        if key_result.result.metric in self.metrics:
            # check if new result is type compatible
            if typing_utils.issubtype(
                key_result.result.var_type,
                self.metrics[key_result.result.metric],
            ):
                self.results.append(key_result)
            else:
                raise WrongMetricTypeException(
                    "New profiling result of metric "
                    + key_result.result.metric
                    + " is not compatible "
                    "with the intended "
                    "metric type"
                )
        else:
            self.metrics[key_result.result.metric] = key_result.result.var_type
            self.results.append(key_result)


class WrongMetricTypeException(Exception):
    """Raised if a profiling result is passed with the wrong metric."""
