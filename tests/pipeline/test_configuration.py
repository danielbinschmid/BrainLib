import unittest
from brainlib.pipeline import *
from .custom_classes import CustomTask, CustomSchema


class Configuration(unittest.TestCase):
    def test_create_instances(self):
        """Configuration test involving three meta nodes."""

        # node schema for begin and end nodes
        node_schema = CustomSchema(
            output_variables={None: [Variable("random_input", int)]},
            input_variables=[Variable("random_output", int)],
        )

        # config params with default values
        a_1 = ConfigParam(Variable("A_1", int), 0)
        b_1 = ConfigParam(Variable("B_1", int), 1)
        b_2 = ConfigParam(Variable("B_2", str), "bsc")
        b_3 = ConfigParam(Variable("B_3", float), 0.56)
        c_1 = ConfigParam(Variable("C_1", str), "bsdc")
        c_2 = ConfigParam(Variable("C_2", float), 0.78)

        # config schemes
        config_schema_a = MetaNodeConfigSchema({a_1.identifier: a_1})
        config_schema_b = MetaNodeConfigSchema(
            {b_1.identifier: b_1, b_2.identifier: b_2, b_3.identifier: b_3}
        )
        config_schema_c = MetaNodeConfigSchema(
            {c_1.identifier: c_1, c_2.identifier: c_2}
        )

        # meta nodes
        a = MetaNode(
            begin_node=Node(name="begin_a", schema=node_schema),
            end_node=Node("end_a", node_schema),
            config_schema=config_schema_a,
            name="A",
        )
        b = MetaNode(
            begin_node=Node(name="begin_b", schema=node_schema),
            end_node=Node("end_b", node_schema),
            config_schema=config_schema_b,
            name="B",
        )
        c = MetaNode(
            begin_node=Node(name="begin_b", schema=node_schema),
            end_node=Node("end_b", node_schema),
            config_schema=config_schema_c,
            name="C",
        )

        # meta pipeline
        pipeline = MetaPipeline(name_id="custom_pipeline_test_1", meta_nodes=[a, b, c])

        pipeline_config_schema = MetaPipelineConfigSchema(
            node_schemes=[config_schema_a, config_schema_b, config_schema_c]
        )
        # TODO: MetaPipelineConfigSchema might be redundant

        # config param values
        a_1_extended = ConfigParamValues(a_1.identifier, [0, 1, 2, 3])
        b_1_extended = ConfigParamValues(b_1.identifier, [1, 2])
        b_2_extended = ConfigParamValues(b_2.identifier, ["bsc", "bsdc", "vtb"])
        b_3_extended = ConfigParamValues(b_3.identifier, [b_3.default_value])

        # meta node configs
        a_extended = MetaNodeConfig(a, extended_params=[a_1_extended])
        b_extended = MetaNodeConfig(
            b, extended_params=[b_1_extended, b_2_extended, b_3_extended]
        )

        # test create instances for extended config for MetaNode a
        a_instances = a_extended.create_instances()
        self.assertTrue(len(a_instances) == len(a_1_extended.values))
        self.assertTrue(len(a_instances) == 4)
        for i in range(len(a_instances)):
            self.assertTrue(a_instances[i].meta_node == a)
            self.assertTrue(a_instances[i].values["A_1"] == i)

        # test create instances for extended config for MetaNode b
        # b_instances = b_extended.create_instances()

        # create_instances from MetaNodeConfig and test on correctness
        # configure two extended meta pipelines via MetaPipelineConfig
        # create_instances from MetaPipelineConfig and test on correctness
        # Add both MetaPipelineConfig to a MetaPipelineConfigSet
        # create_instances from MetaPipelineConfigSet and test on correctness
        # self.assertTrue(False)


if __name__ == "__main__":
    unittest.main()
