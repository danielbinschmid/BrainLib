import unittest
from brainlib import BrainLib, Config
from .example_node_schemas import (
    BasicStartNode,
    SumIntsNodeSchema,
    PrintIntNodeSchema,
)
from brainlib.pipeline.execution.pipeline_execution_status import (
    PipelineExecutionStatus,
)
from .example_node_schemas_from_task_extended import *
from brainlib.pipeline.execution import (
    PipelineExecutor,
    MultiProcessingExecutor,
    RayPipelineExecutor
)
from brainlib.pipeline.task import (
    task_decorator,
    generate_node_schema
)
from typing import Optional


@generate_node_schema
def raw_start() -> None:
    return


class TestExecutionWorkflow(unittest.TestCase):

    def test_simple_acyclic_pipeline_basic(self):
        self.run_simple_acyclic_pipeline_test()

    def test_simple_acyclic_pipeline_ray(self):
        self.run_simple_acyclic_pipeline_test(RayPipelineExecutor())

    def test_simple_acyclic_pipeline_multiprocessing(self):
        self.run_simple_acyclic_pipeline_test(MultiProcessingExecutor())

    def test_acyclic_pipeline_dynamic_split_basic(self):
        self.run_acyclic_pipeline_dynamic_split()

    def test_acyclic_pipeline_dynamic_split_ray(self):
        self.run_acyclic_pipeline_dynamic_split(RayPipelineExecutor())

    def test_acyclic_pipeline_dynamic_split_multiprocessing(self):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node

        Simulated code:
        config = [0,0,0,0,0]
        for value in config:
            value = value + noise
        compute_mean(config)
        """

        print_mean = False
        config_schema = MetaNodeConfigSchema({"signal": (List[int], None)})
        A = MetaNode(
            "A",
            Node("1", raw_start),
            Node("4", ProfilingTask.get_node_schema()),
            config_schema,
        )
        start_node = Node("2", StartTask.get_node_schema())
        start_node.create_input_adapter()
        node_2 = Node("3", NoiseTask.get_node_schema())
        node_2.create_input_adapter()
        A.end_node.create_input_adapter()
        Connection(
            A.config_node.output_adapters[None].properties["signal"],
            start_node.input_adapters[0].properties["signal_in"],
        )
        Connection(
            start_node.output_adapters[None].properties["signal_out"],
            node_2.input_adapters[0].properties["signal_in"],
            ConnectionType.SPLIT,
        )
        Connection(
            node_2.output_adapters[None].properties["signal_out"],
            A.end_node.input_adapters[0].properties["signal_in"],
            ConnectionType.MERGE,
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(
                pipeline,
                [
                    MetaPipelineConfig(
                        pipeline,
                        [
                            MetaNodeConfig(
                                A, [ConfigParamValues("signal", [[0, 0, 0, 0, 0]])]
                            ),
                        ],
                    )
                ],
            ),
            executor=MultiProcessingExecutor()
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result <= 0.5)
        self.assertTrue(result.results[0].result.result >= -0.5)
        self.assertTrue(result.results[0].result.metric == "mean")
        if print_mean:
            print(result.results[0].result.result)
            self.assertTrue(False)

    def test_execution_with_loop_basic(self):
        self.run_execution_with_loop()

    def test_execution_with_loop_ray(self):
        self.run_execution_with_loop(RayPipelineExecutor())

    def test_execution_with_loop_multiprocessing(self):
        """Simple loop execution."""

        A = MetaNode(
            "A",
            Node("1", MultiProcessingStart.get_node_schema()),
            Node("4", MultiProcessingEndNode.get_node_schema()),
            MetaNodeConfigSchema({}),
        )
        start_of_loop_node = Node("2", MultiProcessingStartOfLoop.get_node_schema())
        start_of_loop_node.create_input_adapter()
        start_of_loop_node.create_input_adapter()
        loop_exit_node = Node("3", MultiProcessingLoopExit.get_node_schema())
        loop_exit_node.create_input_adapter()
        A.end_node.create_input_adapter()

        print(start_of_loop_node.input_adapters[0].properties)
        print(start_of_loop_node.input_adapters[1].properties)
        Connection(
            A.begin_node.output_adapters[None].properties["return_0"],
            start_of_loop_node.input_adapters[0].properties["x"],
        )
        Connection(
            start_of_loop_node.output_adapters[None].properties["return_0"], #TODO fix KeyError / Invalid pipeline execution if "return_0"
            loop_exit_node.input_adapters[0].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapters[None].properties["x"],
            start_of_loop_node.input_adapters[1].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapters["break"].properties["x"],
            A.end_node.input_adapters[0].properties["x"],
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(
                pipeline,
                [
                    MetaPipelineConfig(
                        pipeline,
                        [
                            MetaNodeConfig(A, []),
                        ],
                    )
                ],
            ),
            executor=MultiProcessingExecutor()
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result == 10)
        self.assertTrue(result.results[0].result.metric == "int")

    def run_simple_acyclic_pipeline_test(self, executor: Optional[PipelineExecutor] = None):
        """No configuration no splits
        BaseExecutor is used for execution

        simulated code:
        sum = 1 (Task "1")
        sum = sum + sum (Task "2")
        sum = sum + sum (Task "3")
        print(sum) (Task "4")
        """
        show_prints = False
        A = MetaNode(
            begin_node=Node("1", BasicStartNode()),
            end_node=Node("2", SumIntsNodeSchema({"x": int, "y": int})),
            config_schema=MetaNodeConfigSchema({}),
            id_="A",
        )
        A.end_node.create_input_adapter()
        Connection(
            A.begin_node.output_adapters[None].properties["a"],
            A.end_node.input_adapters[0].properties["x"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            A.begin_node.output_adapters[None].properties["a"],
            A.end_node.input_adapters[0].properties["y"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        B = MetaNode(
            begin_node=Node(
                "3",
                SumIntsNodeSchema(input_variables={"x": int, "y": int}),
            ),
            end_node=Node(
                "4",
                PrintIntNodeSchema("x"),
            ),
            config_schema=MetaNodeConfigSchema({}),
            id_="B",
        )
        B.begin_node.create_input_adapter()
        B.end_node.create_input_adapter()
        Connection(
            A.end_node.output_adapters[None].properties["sum"],
            B.begin_node.input_adapters[0].properties["x"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            A.end_node.output_adapters[None].properties["sum"],
            B.begin_node.input_adapters[0].properties["y"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            B.begin_node.output_adapters[None].properties["sum"],
            B.end_node.input_adapters[0].properties["x"],
            ConnectionType.NO_SPLIT,
        )
        sum_ints_pipeline = MetaPipeline(id_="sum_ints", meta_nodes=[A, B])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(sum_ints_pipeline)
        result = instance.execute_pipeline(
            MetaPipelineConfigSet(
                sum_ints_pipeline,
                [
                    MetaPipelineConfig(
                        sum_ints_pipeline,
                        [MetaNodeConfig(A, []), MetaNodeConfig(B, [])],
                    )
                ],
            ),
            executor=executor
        )
        status = result.status
        results = result.result
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(results.results[0].result.result == 4)
        self.assertTrue(results.results[0].result.metric == "sum")
        if show_prints:
            self.assertTrue(False)

    def run_acyclic_pipeline_dynamic_split(self, executor: Optional[PipelineExecutor] = None):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node

        Simulated code:
        config = [0,0,0,0,0]
        for value in config:
            value = value + noise
        compute_mean(config)
        """

        @task_decorator
        def start() -> None:
            return

        print_mean = False
        config_schema = MetaNodeConfigSchema({"signal": (List[int], None)})
        A = MetaNode(
            "A",
            Node("1", start.get_node_schema()),
            Node("4", ProfilingTask.get_node_schema()),
            config_schema,
        )
        start_node = Node("2", StartTask.get_node_schema())
        start_node.create_input_adapter()
        node_2 = Node("3", NoiseTask.get_node_schema())
        node_2.create_input_adapter()
        A.end_node.create_input_adapter()
        Connection(
            A.config_node.output_adapters[None].properties["signal"],
            start_node.input_adapters[0].properties["signal_in"],
        )
        Connection(
            start_node.output_adapters[None].properties["signal_out"],
            node_2.input_adapters[0].properties["signal_in"],
            ConnectionType.SPLIT,
        )
        Connection(
            node_2.output_adapters[None].properties["signal_out"],
            A.end_node.input_adapters[0].properties["signal_in"],
            ConnectionType.MERGE,
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(
                pipeline,
                [
                    MetaPipelineConfig(
                        pipeline,
                        [
                            MetaNodeConfig(
                                A, [ConfigParamValues("signal", [[0, 0, 0, 0, 0]])]
                            ),
                        ],
                    )
                ],
            ),
            executor=executor
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result <= 0.5)
        self.assertTrue(result.results[0].result.result >= -0.5)
        self.assertTrue(result.results[0].result.metric == "mean")
        if print_mean:
            print(result.results[0].result.result)
            self.assertTrue(False)

    def run_execution_with_loop(self, executor: Optional[PipelineExecutor] = None):
        """Simple loop execution."""

        @task_decorator
        def start() -> int:
            return 3

        @task_decorator
        def start_of_loop(x: int) -> int:
            return x

        class LoopExit(TaskExtended):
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

        @task_decorator
        def end_node(x: int) -> None:
            return

        A = MetaNode(
            "A",
            Node("1", start.get_node_schema()),
            Node("4", end_node.get_node_schema()),
            MetaNodeConfigSchema({}),
        )
        start_of_loop_node = Node("2", start_of_loop.get_node_schema())
        start_of_loop_node.create_input_adapter()
        start_of_loop_node.create_input_adapter()
        loop_exit_node = Node("3", LoopExit.get_node_schema())
        loop_exit_node.create_input_adapter()
        A.end_node.create_input_adapter()

        print(start_of_loop_node.input_adapters[0].properties)
        print(start_of_loop_node.input_adapters[1].properties)
        Connection(
            A.begin_node.output_adapters[None].properties["return_0"],
            start_of_loop_node.input_adapters[0].properties["x"],
        )
        Connection(
            start_of_loop_node.output_adapters[None].properties["return_0"],
            loop_exit_node.input_adapters[0].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapters[None].properties["x"],
            start_of_loop_node.input_adapters[1].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapters["break"].properties["x"],
            A.end_node.input_adapters[0].properties["x"],
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(
                pipeline,
                [
                    MetaPipelineConfig(
                        pipeline,
                        [
                            MetaNodeConfig(A, []),
                        ],
                    )
                ],
            ),
            executor=executor
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result == 10)
        self.assertTrue(result.results[0].result.metric == "int")

    def test_profiling_via_execution_black_box(self):
        """Tests execution profiling via black box execution."""
        print_data_frame = False

        @task_decorator
        def start() -> None:
            return

        config_schema_A = MetaNodeConfigSchema({"signal": (List[float], [0, 1, 2, 3])})
        A = MetaNode(
            "A",
            Node("1", start.get_node_schema()),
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
                self, inputs: Dict[str, Any]
            ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
                assert "switch1" in inputs
                return (
                    {},
                    None,
                    [
                        KeyResultMapping(
                            [Key("beat", "galaxy_surfing")], Result("BPM", 95, int)
                        )
                    ],
                )

        class Pitch(TaskExtended):
            input_variables = {"switch2": int}
            output_variables = {None: {}}

            def __init__(self, node: Node):
                super().__init__(node)

            def run(
                self, inputs: Dict[str, Any]
            ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
                assert "switch2" in inputs
                return (
                    {},
                    None,
                    [
                        KeyResultMapping(
                            [Key("vocal", "JPEGMafia")], Result("pitch", "c_sharp", str)
                        )
                    ],
                )

        B = MetaNode(
            "B",
            Node("1", start.get_node_schema()),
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

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(pipeline, [MetaPipelineConfig(pipeline, [])])
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        result_dict = result.to_dict()
        self.assertTrue(
            result_dict["signal"] == [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]]
        )
        self.assertTrue(result_dict["switch1"] == [1, 1, 1])
        self.assertTrue(result_dict["switch2"] == [-1, -1, -1])
        self.assertTrue(result_dict["meta_node"] == ["A", "B", "B"])
        self.assertTrue(result_dict["beat"] == [None, "galaxy_surfing", None])
        self.assertTrue(result_dict["vocal"] == [None, None, "JPEGMafia"])
        self.assertTrue(result_dict["metric"] == ["mean", "BPM", "pitch"])
        self.assertTrue(result_dict["result_value"] == [1.5, 95, "c_sharp"])
        keys = list(result_dict.keys())
        self.assertTrue(keys[0] == "signal")
        self.assertTrue(keys[1] == "switch1")
        self.assertTrue(keys[2] == "switch2")
        self.assertTrue(keys[3] == "meta_node")
        self.assertTrue(keys[4] == "beat")
        self.assertTrue(keys[5] == "vocal")
        self.assertTrue(keys[6] == "metric")
        self.assertTrue(keys[7] == "result_value")
        self.assertTrue(len(keys) == 8)
        df = result.to_pandas_data_frame()
        if print_data_frame:
            print(df)
            self.assertTrue(False)

    def test_connection_between_meta_nodes(self):
        """Tests, whether meta nodes can be appropriately connected."""

        @task_decorator
        def a() -> int:
            return 5

        @task_decorator
        def b(a: int) -> str:
            return str(a)

        @task_decorator
        def c(a: int, b: str):
            self.assertTrue(str(a) == b)

        node_a = Node("a", a.get_node_schema())
        node_b = Node("b", b.get_node_schema())
        node_c = Node("c", c.get_node_schema())
        A = MetaNode("A", end_node=node_a)
        B = MetaNode("B", node_b, node_b)
        C = MetaNode("C", begin_node=node_c)
        B.begin_node.create_input_adapter()
        C.begin_node.create_input_adapter()
        print(len(B.begin_node.input_adapters[0].properties))
        print(C.begin_node.input_adapters[0].properties)
        Connection(
            A.end_node.output_adapters[None].properties["return_0"],
            B.begin_node.input_adapters[0].properties["a"],
        )
        Connection(
            B.end_node.output_adapters[None].properties["return_0"],
            C.begin_node.input_adapters[0].properties["b"],
        )
        Connection(
            A.end_node.output_adapters[None].properties["return_0"],
            C.begin_node.input_adapters[0].properties["a"],
        )

        pipeline = MetaPipeline("pipeline", [A, B, C])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            MetaPipelineConfigSet(pipeline, [MetaPipelineConfig(pipeline, [])])
        )
        status = execution_result.status
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)


if __name__ == "__main__":
    unittest.main()
