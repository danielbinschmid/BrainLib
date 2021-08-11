import unittest
from brainlib.pipeline import *
from .example_node_schemas import (
    BasicStartNode,
    SumIntsNodeSchema,
    PrintIntNodeSchema,
    DynamicStartNodeSchema,
)
from brainlib.pipeline.execution.instance import Instance
from brainlib.pipeline.execution.instance import ExecutorType
from brainlib.pipeline.constraints import *
from brainlib.pipeline.execution.pipeline_execution_status import (
    PipelineExecutionStatus,
)
from .example_node_schemas_from_task_extended import *
import numpy as np


class TestExecutionWorkflow(unittest.TestCase):
    def test_simple_acyclic_pipeline(self):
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
            id="A",
        )
        A.end_node.create_input_adapter()
        Connection(
            A.begin_node.output_adapter[None].properties["a"],
            A.end_node.input_adapter[0].properties["x"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            A.begin_node.output_adapter[None].properties["a"],
            A.end_node.input_adapter[0].properties["y"],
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
            id="B",
        )
        B.begin_node.create_input_adapter()
        B.end_node.create_input_adapter()
        Connection(
            A.end_node.output_adapter[None].properties["sum"],
            B.begin_node.input_adapter[0].properties["x"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            A.end_node.output_adapter[None].properties["sum"],
            B.begin_node.input_adapter[0].properties["y"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            B.begin_node.output_adapter[None].properties["sum"],
            B.end_node.input_adapter[0].properties["x"],
            ConnectionType.NO_SPLIT,
        )
        sum_ints_pipeline = MetaPipeline(name_id="sum_ints", meta_nodes=[A, B])

        instance = Instance({ExecutorType.BASIC})
        instance.register_pipeline(sum_ints_pipeline)
        sum_ints_parsed_pipeline = ParsedPipeline(sum_ints_pipeline)
        status, results = instance.execute(
            sum_ints_parsed_pipeline,
            ExecutorType.BASIC,
            sum_ints_pipeline.name_id,
            InstanceMetaPipelineConfig(
                sum_ints_pipeline,
                [InstanceMetaNodeConfig(A, {}), InstanceMetaNodeConfig(B, {})],
            ),
        )
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(results.results[0].result.result == 4)
        self.assertTrue(results.results[0].result.metric == "sum")
        if show_prints:
            self.assertTrue(False)

    def test_acycle_pipeline_dynamic_split(self):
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
        config_schema = MetaNodeConfigSchema(
            {"signal": ConfigParam(Variable("signal", List[int]))}
        )
        A = MetaNode(
            "A",
            Node("1", start.get_node_schema()),
            Node("4", ProfilingTask.get_node_schema()),
            config_schema,
        )
        start_node = Node("2", StartTask.get_node_schema(), A)
        start_node.create_input_adapter()
        node_2 = Node("3", NoiseTask.get_node_schema(), A)
        node_2.create_input_adapter()
        A.end_node.create_input_adapter()
        Connection(
            A.config_node.output_adapter[None].properties["signal"],
            start_node.input_adapter[0].properties["signal_in"],
        )
        Connection(
            start_node.output_adapter[None].properties["signal_out"],
            node_2.input_adapter[0].properties["signal_in"],
            ConnectionType.SPLIT,
        )
        Connection(
            node_2.output_adapter[None].properties["signal_out"],
            A.end_node.input_adapter[0].properties["signal_in"],
            ConnectionType.MERGE,
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = Instance({ExecutorType.BASIC})
        instance.register_pipeline(pipeline)
        parsed_pipeline = ParsedPipeline(pipeline)
        config_instance = InstanceMetaPipelineConfig(
            pipeline, [InstanceMetaNodeConfig(A, {"signal": [0, 0, 0, 0, 0]})]
        )
        status, result = instance.execute(
            parsed_pipeline, ExecutorType.BASIC, "pipeline", config_instance
        )
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result <= 0.5)
        self.assertTrue(result.results[0].result.result >= -0.5)
        self.assertTrue(result.results[0].result.metric == "mean")
        if print_mean:
            print(result.results[0].result.result)
            self.assertTrue(False)

    def test_execution_with_loop(self):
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

            def __init__(self, node: Node, result_acceptor: ResultAcceptor):
                super().__init__(node, result_acceptor)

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
        start_of_loop_node = Node("2", start_of_loop.get_node_schema(), A)
        start_of_loop_node.create_input_adapter()
        start_of_loop_node.create_input_adapter()
        loop_exit_node = Node("3", LoopExit.get_node_schema(), A)
        loop_exit_node.create_input_adapter()
        A.end_node.create_input_adapter()

        print(start_of_loop_node.input_adapter[0].properties)
        print(start_of_loop_node.input_adapter[1].properties)
        Connection(
            A.begin_node.output_adapter[None].properties["return_0"],
            start_of_loop_node.input_adapter[0].properties["x"],
        )
        Connection(
            start_of_loop_node.output_adapter[None].properties["return_0"],
            loop_exit_node.input_adapter[0].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapter[None].properties["x"],
            start_of_loop_node.input_adapter[1].properties["x"],
        )
        Connection(
            loop_exit_node.output_adapter["break"].properties["x"],
            A.end_node.input_adapter[0].properties["x"],
        )
        pipeline = MetaPipeline("pipeline", [A])

        instance = Instance({ExecutorType.BASIC})
        instance.register_pipeline(pipeline)
        parsed_pipeline = ParsedPipeline(pipeline)
        status, result = instance.execute(
            parsed_pipeline,
            ExecutorType.BASIC,
            "pipeline",
            InstanceMetaPipelineConfig(pipeline, [InstanceMetaNodeConfig(A, {})]),
        )
        self.assertTrue(status == PipelineExecutionStatus.SUCCESS)
        self.assertTrue(result.results[0].result.result == 10)
        self.assertTrue(result.results[0].result.metric == "int")


if __name__ == "__main__":
    unittest.main()
