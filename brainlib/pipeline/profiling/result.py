from __future__ import annotations
from typing import Any, Type


class Result:
    """
    Defines a profiling result object.

    Since it will be checked whether the result has the correct metric type, this class additionally consists of the
    metric identifier and the result type.
    """

    metric: str
    """Metric of the profiling result."""
    result: Any
    """Profiling result value."""
    var_type: Type
    """The type of the result value."""

    def __init__(self, metric: str, result: Any, var_type: Type):
        """Creates a new Result instance.

        Args:
            metric: The metric of the profiling result.
            result: The profiling result value.
            var_type: The type of the result value."""
        self.metric = metric
        self.result = result
        self.var_type = var_type
