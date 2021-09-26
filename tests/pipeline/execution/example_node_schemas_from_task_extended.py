from typing import Dict, Any, Tuple, Optional, List, Type
import numpy as np
from brainlib.pipeline import *


class StartTask(TaskExtended):
    """Basic start task. Returns the input."""

    input_variables: Dict[str, Type] = {"signal_in": List[int]}
    output_variables: Dict[Optional[str], Dict[str, Type]] = {
        None: {"signal_out": List[int]}
    }

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "signal_in" in inputs
        return {"signal_out": inputs["signal_in"]}, None


class NoiseTask(TaskExtended):
    """Takes an integer and adds uniform additive noise (U(-0.5, 0.5))"""

    input_variables = {"signal_in": int}
    output_variables = {None: {"signal_out": float}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "signal_in" in inputs
        noise = np.random.uniform(low=-0.5, high=0.5, size=None)
        return {"signal_out": inputs["signal_in"] + noise}, None


class ProfilingTask(TaskExtended):
    """Computes the mean of a list of floats and profiles it as metric 'mean'"""

    input_variables = {"signal_in": List[float]}
    output_variables = {}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "signal_in" in inputs
        mean = 0
        for input_ in inputs["signal_in"]:
            mean += input_
        mean = mean / len(inputs["signal_in"])
        result_acceptor.add_result(mean=Param(mean, float))
        return {}, None


class FinalTaskWithResult(TaskExtended):
    """Just return the input"""

    input_variables = {"x": int}
    output_variables = {}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "x" in inputs
        result_acceptor.add_result(x=Param(inputs["x"], int))
        return {}, None
