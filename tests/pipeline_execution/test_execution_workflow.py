import unittest
from brainlib.pipeline import *
from .example_node_schemas import BasicStartNode, SumIntsNodeSchema, PrintIntNodeSchema
from brainlib.pipeline.execution.instance import Instance
from brainlib.pipeline.execution.instance import ExecutorType
from brainlib.pipeline.constraints import *
from brainlib.pipeline.execution.pipeline_execution_status import (
    PipelineExecutionStatus,
)


class TestExecutionWorkflow(unittest.TestCase):
    def test_simple_acyclic_pipeline(self):
        """No configuration no profiling

        simulated code:
        sum = 1 (Task "1")
        sum = sum + sum (Task "2")
        sum = sum + sum (Task "3")
        print(sum) (Task "4")
        """
        show_prints = False
        A = MetaNode(
            begin_node=Node("1", BasicStartNode()),
            end_node=Node(
                "2", SumIntsNodeSchema([Variable("x", int), Variable("y", int)])
            ),
            config_schema=MetaNodeConfigSchema({}),
            id="A",
        )
        A.end_node.create_input_adapter()
        Connection(
            A.end_node.input_adapters[0].properties["x"],
            A.begin_node.output_adapters[None].properties["a"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            A.end_node.input_adapters[0].properties["y"],
            A.begin_node.output_adapters[None].properties["a"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        B = MetaNode(
            begin_node=Node(
                "3",
                SumIntsNodeSchema(
                    input_variables=[Variable("x", int), Variable("y", int)]
                ),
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
            B.begin_node.input_adapters[0].properties["x"],
            A.end_node.output_adapters[None].properties["sum"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            B.begin_node.input_adapters[0].properties["y"],
            A.end_node.output_adapters[None].properties["sum"],
            connection_type=ConnectionType.NO_SPLIT,
        )
        Connection(
            B.end_node.input_adapters[0].properties["x"],
            B.begin_node.output_adapters[None].properties["sum"],
            ConnectionType.NO_SPLIT,
        )
        sum_ints_pipeline = MetaPipeline(name_id="sum_ints", meta_nodes=[A, B])

        instance = Instance({ExecutorType.BASIC})
        instance.register_pipeline(sum_ints_pipeline)
        sum_ints_parsed_pipeline = ParsedPipeline([A.begin_node])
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


if __name__ == "__main__":
    unittest.main()
