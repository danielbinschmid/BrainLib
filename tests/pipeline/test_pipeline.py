import unittest
from brainlib.pipeline import *
from brainlib.pipeline.configuration.meta_pipeline_config import MetaPipelineConfig
from brainlib.pipeline.configuration.meta_pipeline_config_set import (
    MetaPipelineConfigSet,
)
from typing import List, Dict


class CustomTask(Task):
    """Custom task implementation for test purposes."""

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(self, input_properties: List[int]):
        print(input_properties)


class CustomSchema(NodeSchema):
    """Custom node schema implementation for test purposes."""

    def __init__(
        self,
        output_variables: Dict[str, List[Variable]],
        input_variables: List[Variable],
    ):
        super().__init__(output_variables, input_variables)

    def create_task(self, node: Node, result_acceptor: ResultAcceptor):
        return CustomTask(node, result_acceptor)


class Interfaces(unittest.TestCase):
    """Tests the NodeSchema and Task interfaces."""

    def test_schema(self):
        self.assertTrue(issubclass(CustomSchema, NodeSchema))
        schema = CustomSchema(
            output_variables={None: [Variable("a", int)]},
            input_variables=[Variable("a", int)],
        )
        self.assertTrue(isinstance(schema, NodeSchema))

    def test_task(self):
        self.assertTrue(issubclass(CustomTask, Task))

    def test_property(self):
        self.assertTrue(InputProperty, Property)
        self.assertTrue(OutputProperty, Property)


class Instantiation(unittest.TestCase):
    """Ensures, that the pipeline classes can be instantiated without errors."""

    def test_node(self):
        """Instantiation of a single node."""
        node_schema = CustomSchema(
            output_variables={None: [Variable("a", int)]},
            input_variables=[Variable("a", int)],
        )
        node = Node("x", node_schema)
        self.assertTrue(isinstance(node, Node))

    def test_input_adapter(self):
        """Instantiation of an input adapter."""
        i = InputAdapter(
            [InputProperty(Variable("a", int)), InputProperty(Variable("b", float))]
        )
        self.assertTrue(isinstance(i, InputAdapter))

    def test_output_adapter(self):
        """Instantiation of an output adapter."""
        o = OutputAdapter(
            [OutputProperty(Variable("a", int)), OutputProperty(Variable("b", float))],
            case=None,
        )
        self.assertTrue(isinstance(o, OutputAdapter))

    def test_connection(self):
        """Connection instantiation."""
        input_adapter = InputAdapter(
            [InputProperty(Variable("a", int)), InputProperty(Variable("b", float))]
        )
        output_adapter = OutputAdapter(
            [OutputProperty(Variable("a", int)), OutputProperty(Variable("b", float))],
            case=None,
        )
        input_property = InputProperty(Variable("a", int))
        input_property.adapter = input_adapter
        output_property = OutputProperty(Variable("v", int))
        output_property.adapter = output_adapter
        c = Connection(input_property, output_property)
        self.assertTrue(isinstance(c, Connection))

    def test_config_param(self):
        """Instantiation of a configuration parameter."""
        c_p = ConfigParam(Variable("a", int), default_value=4)
        self.assertTrue(isinstance(c_p, ConfigParam))

    def test_config_param_values(self):
        """Instantiation of ConfigParamValues"""
        c_p_v = ConfigParamValues("a", values={4, 5, 6})
        self.assertTrue(isinstance(c_p_v, ConfigParamValues))

    def test_key(self):
        """Instantiation of Key."""
        k = Key("a", "10")
        self.assertTrue(isinstance(k, Key))

    def test_key_result_mapping(self):
        """Instantiation of KeyResultMapping."""
        k_r_m = KeyResultMapping(
            [Key("a", "10")], Result("accuracy", 0.56, var_type=float)
        )
        self.assertTrue(isinstance(k_r_m, KeyResultMapping))

    def test_meta_node_config_schema(self):
        """Instantiation of MetaNodeConfigSchema."""
        m_n_c_s = MetaNodeConfigSchema(
            {"a": ConfigParam(Variable("c", int), default_value=100)}
        )
        self.assertTrue(isinstance(m_n_c_s, MetaNodeConfigSchema))

    def test_meta_pipeline_config_schema(self):
        """Instantiation of MetaPipelineConfigSchema."""
        m_p_c_s = MetaPipelineConfigSchema(
            [
                MetaNodeConfigSchema(
                    {"a": ConfigParam(Variable("s", str), default_value="a")}
                )
            ]
        )
        self.assertTrue(isinstance(m_p_c_s, MetaPipelineConfigSchema))

    def test_meta_pipeline_results(self):
        """Instantiation of MetaPipelineResults."""
        meta_pipeline_results = MetaPipelineResults(
            MetaPipeline("a", []), results=[], metrics=None
        )
        self.assertTrue(isinstance(meta_pipeline_results, MetaPipelineResults))

    def test_property(self):
        """Instantiation of an InputProperty and an OutputProperty."""
        input_prop = InputProperty(Variable("a", int))
        output_prop = OutputProperty(Variable("v", float))
        self.assertTrue(isinstance(input_prop, InputProperty))
        self.assertTrue(isinstance(output_prop, OutputProperty))

    def test_result(self):
        """Instantiation of Result."""
        result = Result(metric="accuracy", result=0.5, var_type=float)
        self.assertTrue(isinstance(result, Result))

    def test_variable(self):
        """Instantiation of a Variable."""
        variable = Variable("a", int)
        self.assertTrue(isinstance(variable, Variable))

    def test_meta(self):
        """First a meta node is instantiated. Based on this meta node, this method ensures that the configuration
        classes can be instantiated correctly. Hence next to MetaNode the instantiation of
        InstanceMetaNodeConfig, MetaPipeline, MetaPipelineConfigInstance, MetaNodeConfig, MetaPipelineConfig,
        MetaPipelineConfigSet and the ResultAcceptor is tested.
        """
        node_schema = CustomSchema(
            output_variables={None: [Variable("a", int)]},
            input_variables=[Variable("a", int)],
        )
        config_schema = MetaNodeConfigSchema(
            {"d": ConfigParam(Variable("d", int), default_value=100)}
        )
        meta_node = MetaNode(
            Node("x", node_schema), Node("y", node_schema), config_schema
        )
        self.assertTrue(isinstance(meta_node, MetaNode))

        # meta node configuration instance
        instance = InstanceMetaNodeConfig(meta_node, values={"a": 1000})
        self.assertTrue(isinstance(instance, InstanceMetaNodeConfig))

        # meta pipeline
        pipeline = MetaPipeline("a", [meta_node])
        self.assertTrue(isinstance(pipeline, MetaPipeline))

        # meta pipeline configuration instance
        pipeline_config_instance = InstanceMetaPipelineConfig(
            pipeline, node_configs=[instance]
        )
        self.assertTrue(
            isinstance(pipeline_config_instance, InstanceMetaPipelineConfig)
        )

        # meta node configuration
        meta_node_config = MetaNodeConfig(
            meta_node, extended_params=[ConfigParamValues("d", {1000, 2000})]
        )
        self.assertTrue(isinstance(meta_node_config, MetaNodeConfig))

        # meta pipeline configuration
        meta_pipeline_config = MetaPipelineConfig(pipeline, [meta_node_config])
        self.assertTrue(isinstance(meta_pipeline_config, MetaPipelineConfig))

        # pipeline config. set
        pipeline_config_set = MetaPipelineConfigSet(pipeline, [meta_pipeline_config])
        self.assertTrue(isinstance(pipeline_config_set, MetaPipelineConfigSet))

        # result acceptor
        result_acceptor = ResultAcceptor(pipeline_config_instance, meta_node)
        self.assertTrue(isinstance(result_acceptor, ResultAcceptor))


if __name__ == "__main__":
    unittest.main()
