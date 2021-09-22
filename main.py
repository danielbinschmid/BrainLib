from brainlib import BrainLib, Config
from brainlib.pipeline import (
    MetaPipeline,
)
import random
from brainlib.pipeline import *
from brainlib import *
from typing import List, Tuple, Optional, Dict, Any
instance = BrainLib(Config(start_webserver=False, log_webserver=True))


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


@instance.generate_node_schema
def random_number() -> int:
    return random.randint(0, 100)


@instance.generate_node_schema
def int_sum(x: int, y: int) -> int:
    return x + y


pipeline = MetaPipeline("test", [], "my test pipeline")
instance.register_pipeline(pipeline)


@generate_node_schema
def start() -> None:
    return

config_schema_A = MetaNodeConfigSchema({"signal": (List[float], [0, 1, 2, 3])})
A = MetaNode(
    "A",
    Node("1", start),
    Node("2", ProfilingTask.get_node_schema()),
    config_schema_A,
)
A.end_node.create_input_adapter()
Connection(
    A.config_node.output_adapters[None].properties["signal"],
    A.end_node.input_adapters[0].properties["signal_in"],
)

config_params = {"switch1": (int, 1), "switch2": (int, -1)}
config_schema_B = MetaNodeConfigSchema(config_params)

class BPM(TaskExtended):
    input_variables = {"switch1": int}
    output_variables = {None: {}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "switch1" in inputs
        result_acceptor.with_key(beat="galaxy_surfing").add_result(
            BPM=Param(95, int)
        )
        return {}, None

class Pitch(TaskExtended):
    input_variables = {"switch2": int}
    output_variables = {None: {}}

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert "switch2" in inputs
        result_acceptor.with_key(vocal="JPEGMafia").add_result(
            pitch=Param("c_sharp", str)
        )
        return {}, None

B = MetaNode(
    "B",
    Node("1", start),
    Node("2.5", Pitch.get_node_schema()),
    config_schema_B,
)
bpm_node = Node("2", BPM.get_node_schema())
bpm_node.create_input_adapter()
B.end_node.create_input_adapter()
Connection(
    output_property=B.config_node.output_adapters[None].properties["switch1"],
    input_property=bpm_node.input_adapters[0].properties["switch1"],
)
Connection(
    output_property=B.config_node.output_adapters[None].properties["switch2"],
    input_property=B.end_node.input_adapters[0].properties["switch2"],
)

pipeline = MetaPipeline("pipeline", [A, B])

instance.register_pipeline(pipeline)

instance.start_webserver()
