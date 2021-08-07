from brainlib.pipeline import Node, MetaNode, MetaPipeline, MetaNodeConfigSchema, Connection, ConfigParam, Variable, ConnectionType
from brainlib.pipeline.constraints import ParsedPipeline
from .test_schemas import schema_registry


default_meta_node_config_schema = MetaNodeConfigSchema({"default": ConfigParam(Variable("default", int))})


def is_pipeline_valid(pipeline: MetaPipeline) -> bool:
    parsed_pipeline = ParsedPipeline(pipeline)
    return len(parsed_pipeline.typing_errors) == 0 and len(parsed_pipeline.constraint_errors) == 0


def test_simple_pipeline():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_1.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_1, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_type_error():
    node_0 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    Connection(input_adapter_0.properties["x"], node_1.output_adapter[None].properties["list"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_1, node_0, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_error_split_marker_on_end():
    node_0 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    Connection(input_adapter_0.properties["x"], node_1.output_adapter[None].properties["list"], ConnectionType.SPLIT)
    meta_pipeline = MetaPipeline("", [MetaNode(node_1, node_0, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_correct_split_and_merge():
    node_0 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    node_2 = Node("", schema_registry["list_none_none"])
    input_adapter_1 = node_2.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_1.output_adapter[None].properties["list"], ConnectionType.SPLIT)
    Connection(input_adapter_1.properties["list"], node_0.output_adapter[None].properties["x"], ConnectionType.MERGE)
    meta_pipeline = MetaPipeline("", [MetaNode(node_1, node_2, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_allowed_double_loop():
    node_0 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_0.create_input_adapter()
    input_adapter_1 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_2 = node_1.create_input_adapter()
    input_adapter_3 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_4 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_2"])
    input_adapter_5 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_none_none"])
    input_adapter_6 = node_4.create_input_adapter()
    node_5 = Node("", schema_registry["none_int_1"])
    Connection(input_adapter_2.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_4.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_5.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_6.properties["x"], node_3.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_3.output_adapter["case1"].properties["x"])
    Connection(input_adapter_0.properties["x"], node_5.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_2.output_adapter["case1"].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_5, node_4, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_simple_correct_loop():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    input_adapter_1 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_2 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_none_none"])
    input_adapter_3 = node_3.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_2.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_2.output_adapter["case1"].properties["x"])
    Connection(input_adapter_3.properties["x"], node_2.output_adapter[None].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_3, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_illegal_double_loop():
    node_0 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_0.create_input_adapter()
    input_adapter_1 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_2 = node_1.create_input_adapter()
    input_adapter_3 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_4 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_2"])
    input_adapter_5 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_none_none"])
    input_adapter_6 = node_4.create_input_adapter()
    node_5 = Node("", schema_registry["none_int_1"])
    Connection(input_adapter_2.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_4.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_5.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_6.properties["x"], node_3.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_3.output_adapter["case1"].properties["x"])
    Connection(input_adapter_0.properties["x"], node_5.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_3.output_adapter["case1"].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_5, node_4, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_illegal_merge():
    node_0 = Node("", schema_registry["none_list_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["list_list_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_list_1"])
    input_adapter_2 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["list_none_none"])
    input_adapter_3 = node_4.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["list"], ConnectionType.SPLIT)
    Connection(input_adapter_1.properties["list"], node_1.output_adapter[None].properties["x"], ConnectionType.MERGE)
    Connection(input_adapter_2.properties["list"], node_1.output_adapter["case1"].properties["x"], ConnectionType.MERGE)
    Connection(input_adapter_3.properties["list"], node_3.output_adapter[None].properties["list"])
    Connection(input_adapter_3.properties["list"], node_2.output_adapter[None].properties["list"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_4, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_illegal_double_loop_static_split():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    input_adapter_1 = node_1.create_input_adapter()
    input_adapter_2 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_3 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_2"])
    input_adapter_4 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["2int_none_none"])
    input_adapter_5 = node_4.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_4.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_3.output_adapter["case1"].properties["x"])
    Connection(input_adapter_2.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_5.properties["x"], node_2.output_adapter["case1"].properties["x"])
    Connection(input_adapter_5.properties["y"], node_3.output_adapter[None].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_4, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_legal_parallel_loop():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    input_adapter_1 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_2 = node_2.create_input_adapter()
    input_adapter_3 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_2"])
    input_adapter_4 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["2int_none_none"])
    input_adapter_5 = node_4.create_input_adapter()
    node_5 = Node("", schema_registry["int_int_2"])
    input_adapter_6 = node_5.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_2.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_5.properties["y"], node_5.output_adapter[None].properties["x"])
    Connection(input_adapter_4.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_6.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_5.output_adapter["case1"].properties["x"])
    Connection(input_adapter_5.properties["x"], node_3.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_3.output_adapter["case1"].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_4, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_loop_fork_input():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_list_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["2int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_1.output_adapter[None].properties["list"], ConnectionType.SPLIT)
    Connection(input_adapter_1.properties["y"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_2.properties["list"], node_2.output_adapter[None].properties["x"], ConnectionType.MERGE)
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_3, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_complex_input_overlap():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_1"])
    input_adapter_2 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_none_none"])
    input_adapter_3 = node_4.create_input_adapter()
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_2.properties["x"], node_1.output_adapter["case1"].properties["x"])
    Connection(input_adapter_3.properties["x"], node_3.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_2.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_2.output_adapter["case1"].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_4, default_meta_node_config_schema)])

    assert not is_pipeline_valid(meta_pipeline)


def test_not_so_simple_valid_select():
    node_0 = Node("", schema_registry["none_int_2"])
    node_1 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_1 = node_2.create_input_adapter()
    Connection(input_adapter_1.properties["x"], node_0.output_adapter["case1"].properties["x"])
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_0.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_0.properties["x"], node_2.output_adapter["case1"].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_1, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)


def test_legal_4select_2loop():
    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    input_adapter_1 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_2 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_2"])
    input_adapter_3 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_int_1"])
    input_adapter_4 = node_4.create_input_adapter()
    node_5 = Node("", schema_registry["int_int_1"])
    input_adapter_5 = node_5.create_input_adapter()
    node_6 = Node("", schema_registry["int_none_none"])
    input_adapter_6 = node_6.create_input_adapter()
    Connection(input_adapter_2.properties["x"], node_1.output_adapter[None].properties["x"])
    Connection(input_adapter_3.properties["x"], node_1.output_adapter["case1"].properties["x"])
    Connection(input_adapter_4.properties["x"], node_2.output_adapter[None].properties["x"])
    Connection(input_adapter_4.properties["x"], node_3.output_adapter[None].properties["x"])
    Connection(input_adapter_5.properties["x"], node_4.output_adapter[None].properties["x"])
    Connection(input_adapter_6.properties["x"], node_2.output_adapter["case1"].properties["x"])
    Connection(input_adapter_6.properties["x"], node_3.output_adapter["case1"].properties["x"])
    Connection(input_adapter_0.properties["x"], node_0.output_adapter[None].properties["x"])
    Connection(input_adapter_1.properties["x"], node_5.output_adapter[None].properties["x"])
    meta_pipeline = MetaPipeline("", [MetaNode(node_0, node_6, default_meta_node_config_schema)])

    assert is_pipeline_valid(meta_pipeline)
