from __future__ import annotations
from typing import List, Dict, Optional, Type, Any, Tuple
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .key_result_mapping import KeyResultMapping
from .key import Key
from collections import OrderedDict
import pandas as pd


class MetaPipelineResults:
    """
    Collects profiling results for a pipeline.

    Each metric has exactly one value type. To ensure uniformity among one metric, the method add_key_result_mapping
    should be used to add one (well allocated) profiling result to the results. To export the results into an
    interpretable data format, the method to_data_frame can be used.
    """

    pipeline: MetaPipeline
    """The associated pipeline."""
    results: List[KeyResultMapping]
    """This attribute contains the collected results."""
    metrics: Dict[str, Type]
    """Maps a metric identifier to exactly one metric type."""

    def __init__(
        self,
        pipeline: MetaPipeline,
        results: List[KeyResultMapping],
        metrics: Optional[Dict[str, Type]] = {},
    ):
        """Creates a new MetaPipelineResult instance.

        Args:
            pipeline: The associated meta pipeline.
            results: The collected profiling results. Defaults to an empty list.
            metrics: The metric types. Each metric has one type."""
        self.pipeline = pipeline
        self.results = results
        self.metrics = metrics


    def to_dict(self, prefixes: bool = False) -> OrderedDict[str, List[Optional[Any]]]:
        """Converts the collected results to an ordered dictionary."""
        self.pipeline.key_generator.unify_keys(self.results, prefixes=prefixes)
        result_dict = OrderedDict()

        # instantiate lists in right order

        # append
        for key_result_mapping in self.results:
            for key in key_result_mapping.keys:
                result_dict[key.identifier].append(key.value)
        d = {'col1': [1, 2], 'col2': [3, 4]}
        df = pd.DataFrame(data=d)
        raise NotImplementedError()


    def to_pandas_data_frame(self):
        """Exports the collected results into a data frame."""
        # TODO: implement method
        df = pd.DataFrame(data=d)
        raise NotImplementedError()

    def to_csv(self):
        """Exports the collected results into a csv file."""
        # TODO: implement method
        raise NotImplementedError()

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
                raise Exception("New profiling result of metric " + key_result.result.metric + " is not compatible "
                                                                                               "with the intended "
                                                                                               "metric type")
        else:
            self.metrics[key_result.result.metric] = key_result.result.var_type
            self.results.append(key_result)
