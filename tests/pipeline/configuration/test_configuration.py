import unittest
from brainlib.pipeline import *
from tests.pipeline.mockup_classes import CustomSchema


class Configuration(unittest.TestCase):
    def test_create_instances(self):
        """Tests if the configuration instances can be created successfully. Involves three meta nodes."""
        print_all_pipeline_configuration_instances = False
        # node schema for begin and end nodes
        node_schema = CustomSchema(
            "schema",
            output_variables={None: {"random_input": int}},
            input_variables={"random_output": int},
        )

        # config params with default values
        a_1 = ConfigParam(Variable("A_1", int), 0)
        b_1 = ConfigParam(Variable("B_1", int), 1)
        b_2 = ConfigParam(Variable("B_2", str), "bsc")
        b_3 = ConfigParam(Variable("B_3", float), 0.56)
        c_1 = ConfigParam(Variable("C_1", str), "bsdc")
        c_2 = ConfigParam(Variable("C_2", float), 0.78)

        # config schemes
        config_schema_a = MetaNodeConfigSchema(
            {a_1.identifier: (a_1.var_type, a_1.default_value)}
        )
        config_schema_b = MetaNodeConfigSchema(
            {
                b_1.identifier: (b_1.var_type, b_1.default_value),
                b_2.identifier: (b_2.var_type, b_2.default_value),
                b_3.identifier: (b_3.var_type, b_3.default_value),
            }
        )
        config_schema_c = MetaNodeConfigSchema(
            {
                c_1.identifier: (c_1.var_type, c_1.default_value),
                c_2.identifier: (c_2.var_type, c_2.default_value),
            }
        )

        # meta nodes
        a = MetaNode(
            begin_node=Node(id_="begin_a", schema=node_schema),
            end_node=Node("end_a", node_schema),
            config_schema=config_schema_a,
            id_="A",
        )
        b = MetaNode(
            begin_node=Node(id_="begin_b", schema=node_schema),
            end_node=Node("end_b", node_schema),
            config_schema=config_schema_b,
            id_="B",
        )
        c = MetaNode(
            begin_node=Node(id_="begin_b", schema=node_schema),
            end_node=Node("end_b", node_schema),
            config_schema=config_schema_c,
            id_="C",
        )

        # meta pipeline
        pipeline = MetaPipeline(id_="custom_pipeline_test_1", meta_nodes=[a, b, c])

        pipeline_config_schema = MetaPipelineConfigSchema(pipeline)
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
        b_instances = b_extended.create_instances()
        self.assertTrue(
            len(b_instances) == len(b_1_extended.values) * len(b_2_extended.values)
        )
        self.assertTrue(len(b_instances) == 6)
        self.assertTrue(
            any(
                instance.values == {"B_1": 1, "B_2": "bsc", "B_3": 0.56}
                for instance in b_instances
            )
        )
        self.assertTrue(
            any(
                instance.values == {"B_1": 1, "B_2": "bsdc", "B_3": 0.56}
                for instance in b_instances
            )
        )
        self.assertTrue(
            any(
                instance.values == {"B_1": 1, "B_2": "vtb", "B_3": 0.56}
                for instance in b_instances
            )
        )
        self.assertTrue(
            any(
                instance.values == {"B_1": 2, "B_2": "bsc", "B_3": 0.56}
                for instance in b_instances
            )
        )
        self.assertTrue(
            any(
                instance.values == {"B_1": 2, "B_2": "bsdc", "B_3": 0.56}
                for instance in b_instances
            )
        )
        self.assertTrue(
            any(
                instance.values == {"B_1": 2, "B_2": "vtb", "B_3": 0.56}
                for instance in b_instances
            )
        )

        # meta pipeline config
        pipeline_config_x_1 = MetaPipelineConfig(pipeline, [a_extended])
        pipeline_config_x_2 = MetaPipelineConfig(pipeline, [b_extended])

        pipeline_config_y = MetaPipelineConfig(pipeline, [a_extended, b_extended])

        # create instances
        x_1_instances = pipeline_config_x_1.create_instances()
        x_2_instances = pipeline_config_x_2.create_instances()
        y_instances = pipeline_config_y.create_instances()

        # test on correctness
        self.assertTrue(len(x_1_instances) == len(a_instances))
        self.assertTrue(len(x_2_instances) == len(b_instances))
        self.assertTrue(len(y_instances) == len(a_instances) * len(b_instances))
        all_instances = x_1_instances + x_2_instances + y_instances
        for instance in all_instances:
            self.assertTrue(len(instance.node_configs) == len(pipeline.meta_nodes))
        if print_all_pipeline_configuration_instances:
            print("x_1_instances:")
            for instance in x_1_instances:
                for node_config in instance.node_configs:
                    print(node_config.values)
            print("x_2_instances:")
            for instance in x_2_instances:
                for node_config in instance.node_configs:
                    print(node_config.values)
            print("y_instances:")
            for instance in y_instances:
                for node_config in instance.node_configs:
                    print(node_config.values)

        # meta pipeline configuration set
        config_set = MetaPipelineConfigSet(
            pipeline, [pipeline_config_x_1, pipeline_config_x_2]
        )
        config_set_instances = config_set.create_instances()

        self.assertTrue(
            len(config_set_instances) == len(x_1_instances) + len(x_2_instances)
        )
        if print_all_pipeline_configuration_instances:
            print("MetaPipelineConfigSet:")
            for instance in config_set_instances:
                for node_config in instance.node_configs:
                    print(node_config.values)
            self.assertTrue(False)

    def test_default_instances(self):
        """Tests if MetaPipelineConfigSchema and MetaNodeConfigSchema works as intended."""
        A = MetaNode("A", config_schema=MetaNodeConfigSchema({"x": (int, 5)}))
        B = MetaNode("B")
        C = MetaNode(
            "C",
            config_schema=MetaNodeConfigSchema(
                {"y": (float, 0.5), "z": (str, "default")}
            ),
        )
        pipeline = MetaPipeline("pipeline", [A, B, C])
        default_instance = MetaPipelineConfigSchema(pipeline).create_default_instance()
        self.assertTrue(len(default_instance.node_configs) == 3)
        self.assertTrue(default_instance.node_configs[0].values["x"] == 5)
        self.assertTrue(default_instance.node_configs[2].values["y"] == 0.5)
        self.assertTrue(default_instance.node_configs[2].values["z"] == "default")


if __name__ == "__main__":
    unittest.main()
