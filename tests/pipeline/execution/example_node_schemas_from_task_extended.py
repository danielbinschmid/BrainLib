from typing import Dict, Any, Tuple, Optional, List, Type
import numpy as np
from brainlib.pipeline import *


class RawStart(TaskExtended):
    input_variables = {}
    output_variables = {None: {"return_0": None}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
            self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"return_0": None}, None, []


class MultiProcessingStart(TaskExtended):
    input_variables = {}
    output_variables = {None: {"return_0": 3}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
            self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"return_0": 3}, None, []


class MultiProcessingStartOfLoop(TaskExtended):
    input_variables = {"x": int}
    output_variables = {None: {"return_0": int}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
            self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "x" in inputs
        return {"return_0": inputs["x"]}, None, []


class MultiProcessingEndNode(TaskExtended):
    input_variables = {"x": int}
    output_variables = {None: {"return_0": None}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"return_0": None}, None, []


class MultiProcessingLoopExit(TaskExtended):
    input_variables = {"x": int}
    output_variables = {None: {"x": int}, "break": {"x": int}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "x" in inputs
        x = inputs["x"]
        if x < 10:
            x += 1
            return {"x": x}, None, []
        else:
            return (
                {"x": x},
                "break",
                [KeyResultMapping([], Result("int", x, int))],
            )


class StartTask(TaskExtended):
    """Basic start task. Returns the input."""

    input_variables: Dict[str, Type] = {"signal_in": List[int]}
    output_variables: Dict[Optional[str], Dict[str, Type]] = {
        None: {"signal_out": List[int]}
    }

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "signal_in" in inputs
        return {"signal_out": inputs["signal_in"]}, None, []


class NoiseTask(TaskExtended):
    """Takes an integer and adds uniform additive noise (U(-0.5, 0.5))"""

    input_variables = {"signal_in": int}
    output_variables = {None: {"signal_out": float}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "signal_in" in inputs
        noise = np.random.uniform(low=-0.5, high=0.5, size=None)
        return {"signal_out": inputs["signal_in"] + noise}, None, []


class ProfilingTask(TaskExtended):
    """Computes the mean of a list of floats and profiles it as metric 'mean'"""

    input_variables = {"signal_in": List[float]}
    output_variables = {}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "signal_in" in inputs
        mean = 0
        for input in inputs["signal_in"]:
            mean += input
        mean = mean / len(inputs["signal_in"])
        return {}, None, [KeyResultMapping([], Result("mean", mean, var_type=float))]
