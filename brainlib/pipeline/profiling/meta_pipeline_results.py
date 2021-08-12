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
        """Converts the collected results to an ordered dictionary."""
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
        """Exports the collected results into a data frame."""
        d = self.to_dict(prefixes=prefixes)
        df = pd.DataFrame(data=d)
        return df

    def pandas_to_csv(self, filepath: str, prefixes: bool = False) -> None:
        """Exports the collected results into a csv file."""
        df = self.to_pandas_data_frame(prefixes=prefixes)
        df.to_csv(filepath)

    def add_key_result_mapping(self, key_result: KeyResultMapping) -> None:
        """Checks if the metric type is correct and adds it to metrics."""
        # check if metric already exist
        if key_result.result.metric in self.metrics:
            # check if new result is type compatible
            if typing_utils.issubtype(
                key_result.result.var_type,
                self.metrics[key_result.result.metric],
            ):
                self.results.append(key_result)
            else:
                raise Exception(
                    "New profiling result of metric "
                    + key_result.result.metric
                    + " is not compatible "
                    "with the intended "
                    "metric type"
                )
        else:
            self.metrics[key_result.result.metric] = key_result.result.var_type
            self.results.append(key_result)
