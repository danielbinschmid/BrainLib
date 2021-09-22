from brainlib.pipeline import (
    Node,
    MetaNode,
    MetaPipeline,
    MetaNodeConfigSchema,
    Connection,
    ConnectionType,
)
from brainlib.pipeline.constraints import ParsedPipeline
from .test_schemas import schema_registry


default_meta_node_config_schema = MetaNodeConfigSchema({"default": (int, None)})


def is_pipeline_valid(pipeline: MetaPipeline) -> bool:
    """Checks if a MetaPipeline is valid

    Args:
        pipeline: The pipeline to check

    Returns:
        True if the MetaPipeline is valid
    """
    parsed_pipeline = ParsedPipeline(pipeline)
    return (
        len(parsed_pipeline.typing_errors) == 0
        and len(parsed_pipeline.constraint_errors) == 0
    )


def test_simple_pipeline():
    """Tests a simple valid pipeline"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_1.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_0,
                node_1,
                default_meta_node_config_schema,
            )
        ],
    )

    assert is_pipeline_valid(meta_pipeline)


def test_type_error():
    """Test a type error"""

    node_0 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_1.output_adapters[None].properties["list"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_1,
                node_0,
                default_meta_node_config_schema,
            )
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_error_split_marker_on_end():
    """Tests a pipeline where the endNode of a MetaNode has split markers"""

    node_0 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_1.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_1,
                node_0,
                default_meta_node_config_schema,
            )
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_correct_split_and_merge():
    """Tests a simple pipeline with one split and one merge"""

    node_0 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_0.create_input_adapter()
    node_1 = Node("", schema_registry["none_list_1"])
    node_2 = Node("", schema_registry["list_none_none"])
    input_adapter_1 = node_2.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_1.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    Connection(
        input_property=input_adapter_1.properties["list"],
        output_property=node_0.output_adapters[None].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_1,
                node_2,
                default_meta_node_config_schema,
            )
        ],
    )

    assert is_pipeline_valid(meta_pipeline)


def test_allowed_double_loop():
    """Tests a pipeline with two loops (which are not executed concurrently)"""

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
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_6.properties["x"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_5.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_5,
                node_4,
                default_meta_node_config_schema,
            )
        ],
    )

    assert is_pipeline_valid(meta_pipeline)


def test_simple_correct_loop():
    """Tests a pipeline with one loop"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    input_adapter_1 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_2 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_none_none"])
    input_adapter_3 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_0,
                node_3,
                default_meta_node_config_schema,
            )
        ],
    )

    assert is_pipeline_valid(meta_pipeline)


def test_invalid_double_loop():
    """Tests an overlapping and therefore invalid double loop"""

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
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_6.properties["x"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_5.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_5,
                node_4,
                default_meta_node_config_schema,
            )
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_invalid_merge():
    """Tests an invalid merge"""

    node_0 = Node("", schema_registry["none_list_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["list_list_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_list_1"])
    input_adapter_2 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["list_none_none"])
    input_adapter_3 = node_4.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    Connection(
        input_property=input_adapter_1.properties["list"],
        output_property=node_1.output_adapters[None].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    Connection(
        input_property=input_adapter_2.properties["list"],
        output_property=node_1.output_adapters["case1"].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    Connection(
        input_property=input_adapter_3.properties["list"],
        output_property=node_3.output_adapters[None].properties["list"],
    )
    Connection(
        input_property=input_adapter_3.properties["list"],
        output_property=node_2.output_adapters[None].properties["list"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_0,
                node_4,
                default_meta_node_config_schema,
            )
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_invalid_double_loop_static_split():
    """Tests another invalid double loop"""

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
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["y"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode(
                "1",
                node_0,
                node_4,
                default_meta_node_config_schema,
            )
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_valid_parallel_loop():
    """Tests a pipeline where a static split executes two loops in parallel (with no conflict)"""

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
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["y"],
        output_property=node_5.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_6.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_5.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["x"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "", [MetaNode("1", node_0, node_4, default_meta_node_config_schema)]
    )

    assert is_pipeline_valid(meta_pipeline)


def test_merge_delayed_input():
    """Tests a pipeline with a split which uses input before the split"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_list_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["2int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    Connection(
        input_property=input_adapter_1.properties["y"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["list"],
        output_property=node_2.output_adapters[None].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    meta_pipeline = MetaPipeline(
        "", [MetaNode("1", node_0, node_3, default_meta_node_config_schema)]
    )

    assert is_pipeline_valid(meta_pipeline)


def test_complex_input_overlap():
    """Tests an invalid pipeline where two inputs for a property overlap"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_int_1"])
    input_adapter_2 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_none_none"])
    input_adapter_3 = node_4.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_1.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "", [MetaNode("1", node_0, node_4, default_meta_node_config_schema)]
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_complex_valid_select():
    """Tests a complex valid select pipeline"""

    node_0 = Node("", schema_registry["none_int_2"])
    node_1 = Node("", schema_registry["int_none_none"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_1 = node_2.create_input_adapter()
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_0.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "", [MetaNode("1", node_0, node_1, default_meta_node_config_schema)]
    )

    assert is_pipeline_valid(meta_pipeline)


def test_valid_4select_2loop():
    """Tests a pipeline with 2 loops and 4 select cases"""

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
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_1.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_3.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_5.properties["x"],
        output_property=node_4.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_6.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_6.properties["x"],
        output_property=node_3.output_adapters["case1"].properties["x"],
    )
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_5.output_adapters[None].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "", [MetaNode("1", node_0, node_6, default_meta_node_config_schema)]
    )

    assert is_pipeline_valid(meta_pipeline)


def test_invalid_meta_node_split():
    """Tests MetaPipeline with two MetaNodes which are connected
    with an invalid split connection"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_list_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    Connection(
        input_property=input_adapter_2.properties["list"],
        output_property=node_2.output_adapters[None].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode("1", node_0, node_1, default_meta_node_config_schema),
            MetaNode("2", node_2, node_3, default_meta_node_config_schema),
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_valid_meta_pipeline():
    """Tests MetaPipeline with two MetaNodes"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    meta_node_1 = MetaNode("1", node_0, node_1, default_meta_node_config_schema)
    meta_node_2 = MetaNode("2", node_2, node_3, default_meta_node_config_schema)
    meta_pipeline = MetaPipeline(
        "",
        [
            meta_node_1,
            meta_node_2,
        ],
    )
    parsed_pipeline = ParsedPipeline(meta_pipeline)

    assert is_pipeline_valid(meta_pipeline)
    assert parsed_pipeline.nodes[node_0].meta_node == meta_node_1
    assert parsed_pipeline.nodes[node_1].meta_node == meta_node_1
    assert parsed_pipeline.nodes[node_2].meta_node == meta_node_2
    assert parsed_pipeline.nodes[node_3].meta_node == meta_node_2


def test_invalid_end_node_split():
    """Tests MetaPipeline with two MetaNodes where the first end node has a split state"""

    node_0 = Node("", schema_registry["none_list_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["list_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["list"],
        connection_type=ConnectionType.SPLIT,
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["list"],
        output_property=node_2.output_adapters[None].properties["x"],
        connection_type=ConnectionType.MERGE,
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode("1", node_0, node_1, default_meta_node_config_schema),
            MetaNode("2", node_2, node_3, default_meta_node_config_schema),
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_invalid_meta_pipeline_end_node_select():
    """Test invalid MetaPipeline where end node has select cases"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_2"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_1"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_1.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode("1", node_0, node_1, default_meta_node_config_schema),
            MetaNode("2", node_2, node_3, default_meta_node_config_schema),
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)


def test_invalid_meta_pipeline_begin_node_secondary_input():
    """Test invalid MetaPipeline where beginNode has secondary input adapters"""

    node_0 = Node("", schema_registry["none_int_1"])
    node_1 = Node("", schema_registry["int_int_1"])
    input_adapter_0 = node_1.create_input_adapter()
    node_2 = Node("", schema_registry["int_int_2"])
    input_adapter_1 = node_2.create_input_adapter()
    node_3 = Node("", schema_registry["int_none_none"])
    input_adapter_2 = node_3.create_input_adapter()
    node_4 = Node("", schema_registry["int_int_1"])
    input_adapter_3 = node_4.create_input_adapter()
    input_adapter_4 = node_4.create_input_adapter()
    Connection(
        input_property=input_adapter_0.properties["x"],
        output_property=node_0.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_2.properties["x"],
        output_property=node_2.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_3.properties["x"],
        output_property=node_1.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_1.properties["x"],
        output_property=node_4.output_adapters[None].properties["x"],
    )
    Connection(
        input_property=input_adapter_4.properties["x"],
        output_property=node_2.output_adapters["case1"].properties["x"],
    )
    meta_pipeline = MetaPipeline(
        "",
        [
            MetaNode("1", node_0, node_1, default_meta_node_config_schema),
            MetaNode("2", node_4, node_3, default_meta_node_config_schema),
        ],
    )

    assert not is_pipeline_valid(meta_pipeline)
