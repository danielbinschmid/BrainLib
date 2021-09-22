from brainlib.pipeline import (
    MetaPipeline,
    MetaNode,
    MetaNodeConfigSchema,
    MetaPipelineConfigSchema,
    KeyResultMapping,
)
from brainlib.pipeline.profiling.key_generator import KeyGenerator
from brainlib.pipeline.profiling.result_entry import ResultEntry


def test_to_global_mapping():
    """Tests that config parameters are correctly added to the KeyResultMapping"""

    meta_node = MetaNode("A", config_schema=MetaNodeConfigSchema({"param_1": (int, 5)}))
    pipeline = MetaPipeline("pipeline", [meta_node])
    pipeline_config_schema = MetaPipelineConfigSchema(pipeline)
    default_instance = pipeline_config_schema.create_default_instance()
    key_generator = KeyGenerator(default_instance)
    mapping = KeyResultMapping(
        [ResultEntry("local1", None, "test", str)],
        ResultEntry("value", None, True, bool),
    )
    global_mapping = key_generator.to_global_mapping(mapping, meta_node)
    assert global_mapping.keys[0].identifier == "A.param_1"
    assert global_mapping.keys[0].var_type == int
    assert global_mapping.keys[0].value == 5
    assert global_mapping.keys[0].prefix == "c"
    assert global_mapping.keys[1].identifier == "meta_node"
    assert global_mapping.keys[1].var_type == str
    assert global_mapping.keys[1].value == "A"
    assert global_mapping.keys[2].identifier == "local1"
    assert global_mapping.keys[2].var_type == str
    assert global_mapping.keys[2].value == "test"
    assert global_mapping.result.identifier == "value"
    assert global_mapping.result.var_type == bool
    assert global_mapping.result.value is True
