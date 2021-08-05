from __future__ import annotations
from typing import List, Dict
from brainlib.pipeline.meta_pipeline import MetaPipeline
from .key_result_mapping import KeyResultMapping
from typing import Optional, Type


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
    metrics: Optional[Dict[str, Type]]
    """Maps a metric identifier to exactly one metric type."""

    def __init__(
        self,
        pipeline: MetaPipeline,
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
        self.metrics = metrics

    def to_data_frame(self):
        """Exports the collected results into a data frame."""
        # TODO: implement method
        raise NotImplementedError()

    def add_key_result_mapping(self, key_result: KeyResultMapping):
        """Checks if the metric type is correct and adds it to metrics."""
        # TODO: implement method
        self.results.append(key_result)
        raise NotImplementedError()
