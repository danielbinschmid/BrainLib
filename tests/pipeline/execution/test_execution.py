import unittest
import pytest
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
    MultiprocessingPipelineExecutor,
    RayPipelineExecutor,
)
from brainlib.pipeline.task import generate_node_schema
from typing import Optional


@generate_node_schema
def raw_start() -> None:
    return


class TestExecutionWorkflow(unittest.TestCase):
    def test_simple_acyclic_pipeline_basic(self):
        """No configuration no splits
        BaseExecutor used for execution"""
        self.run_simple_acyclic_pipeline_test()

    def test_simple_acyclic_pipeline_ray(self):
        """No configuration no splits
        RayExecutor used for execution"""
        self.run_simple_acyclic_pipeline_test(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_simple_acyclic_pipeline_multiprocessing(self):
        """No configuration no splits
        Multiprocessing Executor used for execution"""
        self.run_simple_acyclic_pipeline_test(MultiprocessingPipelineExecutor())

    def test_acyclic_pipeline_dynamic_split_basic(self):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node
        BaseExecutor used for execution"""
        self.run_acyclic_pipeline_dynamic_split()

    def test_acyclic_pipeline_dynamic_split_ray(self):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node
        RayExecutor used for execution"""
        self.run_acyclic_pipeline_dynamic_split(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_acyclic_pipeline_dynamic_split_multiprocessing(self):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node
        MultiprocessingExecutor used for execution"""
        self.run_acyclic_pipeline_dynamic_split(MultiprocessingPipelineExecutor())

    def test_execution_with_loop_basic(self):
        """Simple loop execution
        BaseExecutor used for execution"""
        self.run_execution_with_loop(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_execution_with_loop_ray(self):
        """Simple loop execution
        RayExecutor used for execution"""
        self.run_execution_with_loop(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_execution_with_loop_multiprocessing(self):
        """Simple loop execution
        MultiprocessingExecutor used for execution"""
        self.run_execution_with_loop(MultiprocessingPipelineExecutor())

    def test_pipeline_failing_task_basic(self):
        """Test proper error handling.
        Pipeline should have status FAILED.
        Using basic executor"""
        self.run_pipeline_failing_task()

    def test_pipeline_failing_task_ray(self):
        """Test proper error handling.
        Pipeline should have status FAILED.
        Using ray executor"""
        self.run_pipeline_failing_task(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_pipeline_failing_task_multiprocessing(self):
        """Test proper error handling.
        Pipeline should have status FAILED.
        Using multiprocessing executor"""
        self.run_pipeline_failing_task(MultiprocessingPipelineExecutor())

    def test_several_executions_on_same_executor_basic(self):
        """Test whether several pipelines can be executed using the same executor.
        Using basic executor"""
        self.run_several_pipelines_with_same_executor_type()

    def test_several_executions_on_same_executor_ray(self):
        """Test whether several pipelines can be executed using the same executor.
        Using ray executor"""
        self.run_several_pipelines_with_same_executor_type(RayPipelineExecutor())
        RayPipelineExecutor.shutdown()

    def test_several_executions_on_same_executor_multiprocessing(self):
        """Test whether several pipelines can be executed using the same executor.
        Using multiprocessing executor"""
        self.run_several_pipelines_with_same_executor_type(
            MultiprocessingPipelineExecutor()
        )

    def run_several_pipelines_with_same_executor_type(
        self, executor: Optional[PipelineExecutor] = None
    ):
        """Several pipelines executed using the same sort of executor.
        Verify that several executions won't mix up any results."""

        @generate_node_schema
        def start_node_one() -> int:
            return 1

        @generate_node_schema
        def start_node_two() -> int:
            return 5

        @generate_node_schema
        def add_node(x: int) -> int:
            return x + 1

        @generate_node_schema
        def final_node(x: int) -> None:
            return

        #  Pipeline One
        A_1 = MetaNode(
            begin_node=Node("1_1", start_node_one),
            end_node=Node("3_1", FinalTaskWithResult.get_node_schema()),
            id_="A_1",
        )
        A_1.end_node.create_input_adapter()

        node_2_1 = Node("2_1", add_node)
        node_2_1.create_input_adapter()

        Connection(
            A_1.begin_node.output_adapters[None].properties["return_0"],
            node_2_1.input_adapters[0].properties["x"],
        )
        Connection(
            node_2_1.output_adapters[None].properties["return_0"],
            A_1.end_node.input_adapters[0].properties["x"],
        )
        pipeline_one = MetaPipeline("pipeline_one", [A_1])

        #  Pipeline Two
        A_2 = MetaNode(
            begin_node=Node("1_2", start_node_two),
            end_node=Node("3_2", FinalTaskWithResult.get_node_schema()),
            id_="A_2",
        )
        A_2.end_node.create_input_adapter()

        node_2_2 = Node("2_2", add_node)
        node_2_2.create_input_adapter()

        Connection(
            A_2.begin_node.output_adapters[None].properties["return_0"],
            node_2_2.input_adapters[0].properties["x"],
        )
        Connection(
            node_2_2.output_adapters[None].properties["return_0"],
            A_2.end_node.input_adapters[0].properties["x"],
        )
        pipeline_two = MetaPipeline("pipeline_two", [A_2])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline_one)
        instance.register_pipeline(pipeline_two)
        execution_one = instance.execute_pipeline(
            "execution_one",
            MetaPipelineConfigSet(
                pipeline_one,
                [MetaPipelineConfig(pipeline_one, [MetaNodeConfig(A_1, [])])],
            ),
            executor=executor,
        )
        execution_two = instance.execute_pipeline(
            "execution_two",
            MetaPipelineConfigSet(
                pipeline_two,
                [MetaPipelineConfig(pipeline_two, [MetaNodeConfig(A_2, [])])],
            ),
            executor=executor,
        )
        status_one = execution_one.status
        status_two = execution_two.status
        self.assertTrue(status_one == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(status_two == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(execution_one.result.results[0].result.value == 2)
        self.assertTrue(execution_two.result.results[0].result.value == 6)

    def run_pipeline_failing_task(self, executor: Optional[PipelineExecutor] = None):
        """No configuration no split.
        Second execution task will fail on purpose.
        """

        @generate_node_schema
        def start_node() -> int:
            return 1

        @generate_node_schema
        def final_node(x: int) -> None:
            return

        @generate_node_schema
        def failing_task(x: int) -> int:
            if x == 1:
                raise TaskExecutionException("This node failed!")
            else:
                return x

        A = MetaNode(
            begin_node=Node("1", start_node), end_node=Node("3", final_node), id_="A"
        )
        A.end_node.create_input_adapter()

        node_2 = Node("2", failing_task)
        node_2.create_input_adapter()

        Connection(
            A.begin_node.output_adapters[None].properties["return_0"],
            node_2.input_adapters[0].properties["x"],
        )
        Connection(
            node_2.output_adapters[None].properties["return_0"],
            A.end_node.input_adapters[0].properties["x"],
        )
        failing_pipeline = MetaPipeline(id_="failing_pipeline", meta_nodes=[A])

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(failing_pipeline)
        with pytest.raises(Exception):
            results = instance.execute_pipeline(
                "pipeline",
                MetaPipelineConfigSet(
                    failing_pipeline,
                    [MetaPipelineConfig(failing_pipeline, [MetaNodeConfig(A, [])])],
                ),
                executor=executor,
            )
            assert results.status == PipelineExecutionStatus.FAILED

    def run_simple_acyclic_pipeline_test(
        self, executor: Optional[PipelineExecutor] = None
    ):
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
            "",
            MetaPipelineConfigSet(
                sum_ints_pipeline,
                [
                    MetaPipelineConfig(
                        sum_ints_pipeline,
                        [MetaNodeConfig(A, []), MetaNodeConfig(B, [])],
                    )
                ],
            ),
            executor=executor,
        )
        status = result.status
        results = result.result
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(results.results[0].result.value == 4)
        self.assertTrue(results.results[0].result.identifier == "sum")
        if show_prints:
            self.assertTrue(False)

    def run_acyclic_pipeline_dynamic_split(
        self, executor: Optional[PipelineExecutor] = None
    ):
        """Simple configuration, dynamic split and merge, 3-node-pipeline, single meta node

        Simulated code:
        config = [0,0,0,0,0]
        for value in config:
            value = value + noise
        compute_mean(config)
        """

        @generate_node_schema
        def start() -> None:
            return

        print_mean = False
        config_schema = MetaNodeConfigSchema({"signal": (List[int], None)})
        A = MetaNode(
            "A",
            Node("1", start),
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
            "",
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
            executor=executor,
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.value <= 0.5)
        self.assertTrue(result.results[0].result.value >= -0.5)
        self.assertTrue(result.results[0].result.identifier == "mean")
        if print_mean:
            print(result.results[0].result.value)
            self.assertTrue(False)

    def run_execution_with_loop(self, executor: Optional[PipelineExecutor] = None):
        """Simple loop execution."""

        @generate_node_schema
        def start() -> int:
            return 3

        @generate_node_schema
        def start_of_loop(x: int) -> int:
            return x

        class LoopExit(TaskExtended):
            input_variables = {"x": int}
            output_variables = {None: {"x": int}, "break": {"x": int}}

            def __init__(self, node: Node):
                super().__init__(node)

            def run(
                self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
            ) -> Tuple[Dict[str, Any], Optional[str]]:
                assert "x" in inputs
                x = inputs["x"]
                if x < 10:
                    x += 1
                    return {"x": x}, None
                else:
                    result_acceptor.add_result(int=Param(x, int))
                    return {"x": x}, "break"

        @generate_node_schema
        def end_node(x: int) -> None:
            return

        A = MetaNode(
            "A",
            Node("1", start),
            Node("4", end_node),
            MetaNodeConfigSchema({}),
        )
        start_of_loop_node = Node("2", start_of_loop)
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
            "",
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
            executor=executor,
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.value == 10)
        self.assertTrue(result.results[0].result.identifier == "int")

    def test_profiling_via_execution_black_box(self):
        """Tests execution profiling via black box execution."""
        print_data_frame = False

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

        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            "", MetaPipelineConfigSet(pipeline, [MetaPipelineConfig(pipeline, [])])
        )
        status = execution_result.status
        result = execution_result.result

        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        result_list = result.to_list()
        self.assertEqual(len(result_list), 3)
        for result_row in result_list:
            keys = list(result_row.keys())
            self.assertEqual(
                keys,
                [
                    "A.signal",
                    "B.switch1",
                    "B.switch2",
                    "meta_node",
                    "beat",
                    "vocal",
                    "mean",
                    "BPM",
                    "pitch",
                ],
            )
            self.assertEqual(result_row["A.signal"], [0, 1, 2, 3])
            self.assertEqual(result_row["B.switch1"], 1)
            self.assertEqual(result_row["B.switch2"], -1)
        self.assertEqual(result_list[0]["meta_node"], "A")
        self.assertEqual(result_list[1]["meta_node"], "B")
        self.assertEqual(result_list[2]["meta_node"], "B")
        self.assertEqual(result_list[0]["mean"], 1.5)
        self.assertEqual(result_list[1]["vocal"], "JPEGMafia")
        self.assertEqual(result_list[1]["pitch"], "c_sharp")
        self.assertEqual(result_list[2]["BPM"], 95)

    def create_test_pipeline(self) -> MetaPipeline:
        """Creates a simple test MetaPipeline with three MetaNodes which executes successfully"""

        @generate_node_schema
        def a() -> int:
            return 5

        @generate_node_schema
        def b(a: int) -> str:
            return str(a)

        @generate_node_schema
        def c(a: int, b: str):
            self.assertTrue(str(a) == b)

        node_a = Node("a", a)
        node_b = Node("b", b)
        node_c = Node("c", c)
        A = MetaNode("A", end_node=node_a)
        B = MetaNode("B", node_b, node_b)
        C = MetaNode("C", begin_node=node_c)
        B.begin_node.create_input_adapter()
        C.begin_node.create_input_adapter()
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

        return MetaPipeline("pipeline", [A, B, C])

    def test_connection_between_meta_nodes(self):
        """Tests, whether meta nodes can be appropriately connected."""

        pipeline = self.create_test_pipeline()
        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            "", MetaPipelineConfigSet(pipeline, [MetaPipelineConfig(pipeline, [])])
        )
        status = execution_result.status
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)

    def test_execute_meta_pipeline_config(self):
        """Tests executing a pipeline with a MetaPipelineConfig instead of a MetaPipelineConfigSet."""

        pipeline = self.create_test_pipeline()
        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            "", MetaPipelineConfig(pipeline, [])
        )
        status = execution_result.status
        self.assertEqual(status, PipelineExecutionStatus.SUCCESS)
        self.assertEqual(len(instance.get_pipeline_executions(pipeline)), 1)

    def test_execute_instance_meta_pipeline_config(self):
        """Tests executing a pipeline with a InstanceMetaPipelineConfig instead of a MetaPipelineConfigSet."""

        pipeline = self.create_test_pipeline()
        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            "",
            InstanceMetaPipelineConfig(
                pipeline,
                [
                    InstanceMetaNodeConfig(meta_node, {})
                    for meta_node in pipeline.meta_nodes
                ],
            ),
        )
        status = execution_result.status
        self.assertEqual(status, PipelineExecutionStatus.SUCCESS)
        self.assertEqual(len(instance.get_pipeline_executions(pipeline)), 1)

    def test_injected_result_acceptor(self):
        """Tests injecting ResultAcceptor via generate_node_schema"""

        @generate_node_schema
        def start() -> int:
            return 5

        @generate_node_schema
        def end(a: int, result_acceptor: ResultAcceptor):
            result_acceptor.with_key(local=1).add_result(result=a)

        start_node = Node("start", start)
        end_node = Node("end", end)
        end_node_input_adapter = end_node.create_input_adapter()
        Connection(
            start_node.output_adapters[None].properties["return_0"],
            end_node_input_adapter.properties["a"],
        )
        meta_node = MetaNode("meta_node", begin_node=start_node, end_node=end_node)
        pipeline = MetaPipeline("meta_pipeline", [meta_node])
        instance = BrainLib(Config(start_webserver=False))
        instance.register_pipeline(pipeline)
        execution_result = instance.execute_pipeline(
            "", MetaPipelineConfig(pipeline, [])
        )
        results = execution_result.result.to_list()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["local"], 1)
        self.assertEqual(results[0]["result"], 5)


if __name__ == "__main__":
    unittest.main()
