from typing import Tuple

import pytest
from brainlib import BrainLib, Config
from flask.testing import FlaskClient

from brainlib.pipeline import (
    MetaPipeline,
    MetaNode,
    InstanceMetaPipelineConfig,
    MetaNodeConfigSchema,
    InstanceMetaNodeConfig,
    ResultAcceptor,
    Node,
    NodeSchema,
)
from brainlib.pipeline.execution import PipelineExecution
from brainlib.webserver.dtos import PlotDTO


@pytest.fixture
def setup() -> Tuple[BrainLib, FlaskClient]:
    """Creates a BrainLib instance without starting the webserver

    Returns:
        The BrainLib instance, and a flask TestClient
    """

    instance = BrainLib(Config(start_webserver=False))
    app = instance._server.app
    with app.test_client() as client:
        return instance, client


def test_get_pipelines(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting the complete list of pipelines"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", [MetaNode("test_node")]))
    response = client.get("/api/meta-pipelines").get_json()
    pipelines = response["array"]
    assert len(pipelines) == 1
    pipeline = pipelines[0]
    assert pipeline["id"] == "test_pipeline"
    assert "metaNodes" not in pipeline


def test_get_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting a specific pipeline"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", [MetaNode("test_node")]))
    pipeline = client.get("/api/meta-pipelines/test_pipeline").get_json()
    assert pipeline["id"] == "test_pipeline"
    meta_nodes = pipeline["metaNodes"]
    assert len(meta_nodes) == 1
    meta_node = meta_nodes[0]
    assert meta_node["id"] == "test_node"


def test_validate_pipeline_by_id(setup: Tuple[BrainLib, FlaskClient]):
    """Tests validating an existing pipeline by id"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", [MetaNode("test_node")]))
    response = client.post("/api/meta-pipelines/test_pipeline/validation").get_json()
    assert response["validationResult"] is True
    assert response["pipelineValidationError"] is None


def test_validate_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests validating an existing pipeline by id"""
    instance, client = setup
    response = client.post(
        "/api/validation",
        json={
            "id": "test_pipeline",
            "description": "test_description",
            "metaNodes": [],
            "connections": [],
        },
    ).get_json()
    assert response["validationResult"] is True
    assert response["pipelineValidationError"] is None


def test_add_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests adding a new pipeline"""
    instance, client = setup
    client.post(
        "/api/meta-pipelines",
        json={
            "id": "test_pipeline",
            "description": "test_description",
            "metaNodes": [],
            "connections": [],
        },
    )
    assert len(instance.pipelines) == 1
    assert "test_pipeline" in instance.pipelines
    assert instance.pipelines["test_pipeline"].description == "test_description"


def test_update_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests updating a specific pipeline"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", [MetaNode("test_node")]))
    client.put(
        "/api/meta-pipelines/test_pipeline",
        json={
            "id": "test_pipeline2",
            "description": "test_description",
            "metaNodes": [],
            "connections": [],
        },
    )
    assert len(instance.pipelines) == 1
    assert "test_pipeline2" in instance.pipelines
    assert "test_pipeline" not in instance.pipelines
    assert instance.pipelines["test_pipeline2"].description == "test_description"


def test_get_schema(setup: Tuple[BrainLib, FlaskClient]):
    """Tests the node schema endpoints"""
    instance, client = setup

    @instance.generate_node_schema
    def test(x: int) -> int:
        return 0

    @instance.generate_node_schema
    def test2(x: str) -> str:
        return ""

    response = client.get("/api/node-schemas").get_json()
    array = response["array"]
    assert "test" in array
    assert "test2" in array
    response = client.get("/api/node-schemas/test").get_json()
    assert response["id"] == "test"
    input_variables = response["inputVariables"]
    assert len(input_variables) == 1
    input_variable = input_variables[0]
    assert input_variable["identifier"] == "x"
    assert input_variable["type"] == "int"


def test_get_pipeline_id_status(setup: Tuple[BrainLib, FlaskClient]):
    """Tests if a specific pipeline id is available"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", []))
    response = client.get("/api/meta-pipelines/test_pipeline/id-status").get_json()
    assert response["available"] is False
    response = client.get("/api/meta-pipelines/test_pipeline2/id-status").get_json()
    assert response["available"] is True


def test_delete_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests deleting a pipeline"""
    instance, client = setup
    instance.register_pipeline(MetaPipeline("test_pipeline", []))
    client.delete("/api/meta-pipelines/test_pipeline")
    assert len(instance.pipelines) == 0


def add_pipeline_execution(instance: BrainLib) -> PipelineExecution:
    """Adds a Pipeline and a PipelineExecution to the instance

    Args:
        instance: Where to add the execution

    Returns:
        The created PipelineExecution
    """
    meta_node = MetaNode(
        "meta_node", config_schema=MetaNodeConfigSchema({"x": (int, None)})
    )
    pipeline = MetaPipeline("test_pipeline", [meta_node])
    instance.register_pipeline(pipeline)
    return instance.execute_pipeline(
        "execution",
        InstanceMetaPipelineConfig(
            pipeline, [InstanceMetaNodeConfig(meta_node, {"x": 0})]
        ),
    )


def test_get_pipeline_executions_by_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting all pipeline executions by pipeline"""
    instance, client = setup
    add_pipeline_execution(instance)
    response = client.get("/api/meta-pipelines/test_pipeline/executions").get_json()
    array = response["array"]
    assert len(array) == 1
    execution = array[0]
    assert execution["id"] == "execution"
    assert "executionStatus" in execution
    assert execution["metaPipelineID"] == "test_pipeline"
    assert execution["totalSubExecutions"] == 1
    assert "finishedSubExecutions" in execution
    assert "metaPipelineConfigSet" not in execution


def test_get_pipeline_executions(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting all pipeline executions"""
    instance, client = setup
    add_pipeline_execution(instance)
    response = client.get("/api/pipeline-executions").get_json()
    array = response["array"]
    assert len(array) == 1
    execution = array[0]
    assert execution["id"] == "execution"
    assert "executionStatus" in execution
    assert execution["metaPipelineID"] == "test_pipeline"
    assert execution["totalSubExecutions"] == 1
    assert "finishedSubExecutions" in execution
    assert "metaPipelineConfigSet" not in execution


def test_get_pipeline_execution(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting a pipeline execution by id"""
    instance, client = setup
    add_pipeline_execution(instance)
    execution = client.get("/api/pipeline-executions/execution").get_json()
    assert execution["id"] == "execution"
    assert "executionStatus" in execution
    assert execution["metaPipelineID"] == "test_pipeline"
    assert execution["totalSubExecutions"] == 1
    assert "finishedSubExecutions" in execution
    assert "metaPipelineConfigSet" in execution


def test_get_execution_id_status(setup: Tuple[BrainLib, FlaskClient]):
    """Tests if a specific execution id is available"""
    instance, client = setup
    add_pipeline_execution(instance)
    response = client.get("/api/pipeline-executions/execution/id-status").get_json()
    assert response["available"] is False
    response = client.get("/api/pipeline-executions/execution2/id-status").get_json()
    assert response["available"] is True


def test_execute_pipeline(setup: Tuple[BrainLib, FlaskClient]):
    """Tests executing a pipeline"""
    instance, client = setup
    add_pipeline_execution(instance)
    response = client.post(
        "/api/meta-pipelines/test_pipeline/executions",
        json={
            "id": "test_execution",
            "config": {
                "metaPipelineConfigs": [
                    {
                        "extendedConfigs": [
                            {
                                "id": "meta_node",
                                "extendedParams": [
                                    {"identifier": "x", "values": [0, 1, 2]}
                                ],
                            }
                        ]
                    }
                ]
            },
        },
    ).get_json()
    assert "test_execution" in instance.pipeline_executions
    assert response["id"] == "test_execution"
    execution = instance.pipeline_executions["test_execution"]
    assert execution.id == "test_execution"
    assert execution.total_sub_executions == 3


def test_get_config_schema(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting the config schema of a MetaPipeline"""
    instance, client = setup
    add_pipeline_execution(instance)
    config_schema = client.get(
        "/api/meta-pipelines/test_pipeline/config-schema"
    ).get_json()
    meta_node_schemas = config_schema["metaNodeConfigSchemas"]
    assert len(meta_node_schemas) == 1
    meta_node_schema = meta_node_schemas[0]
    assert meta_node_schema["id"] == "meta_node"
    params = meta_node_schema["configSchema"]
    assert len(params) == 1
    param = params["x"]
    assert param["identifier"] == "x"
    assert param["type"] == "int"
    assert param["defaultValue"] is None


def test_get_data_frame(setup: Tuple[BrainLib, FlaskClient]):
    """Tests executing a pipeline and getting its dataframe"""
    instance, client = setup

    @instance.generate_node_schema
    def test_node_schema(result_acceptor: ResultAcceptor) -> None:
        result_acceptor.with_key(x="1").add_result(y=2)

    assert isinstance(test_node_schema, NodeSchema)
    meta_node = MetaNode("meta_node", begin_node=Node("node", test_node_schema))
    pipeline = MetaPipeline("test_pipeline", [meta_node])
    instance.register_pipeline(pipeline)
    instance.execute_pipeline(
        "execution",
        InstanceMetaPipelineConfig(pipeline, [InstanceMetaNodeConfig(meta_node, {})]),
    )

    response = client.get("/api/data-frames/execution").get_json()
    data_types = response["dataTypes"]
    assert data_types["x"] == "str"
    assert data_types["y"] == "int"
    data = response["data"]
    assert len(data) == 1
    data_entry = data[0]
    assert data_entry["x"] == "1"
    assert data_entry["y"] == 2


def test_get_plots(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting all plots"""
    instance, client = setup
    instance.plots["test_plot"] = PlotDTO(
        "test_plot", "test_execution", "line", {"entry": 1}, id="test_plot"
    )
    response = client.get("/api/plots").get_json()
    array = response["array"]
    assert len(array) == 1
    plot = array[0]
    assert plot["id"] == "test_plot"
    assert plot["executionID"] == "test_execution"
    assert plot["type"] == "line"
    assert plot["data"]["entry"] == 1


def test_get_plot(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting a plot by id"""
    instance, client = setup
    instance.plots["test_plot"] = PlotDTO(
        "test_plot", "test_execution", "line", {"entry": 1}, id="test_plot"
    )
    plot = client.get("/api/plots/test_plot").get_json()
    assert plot["id"] == "test_plot"
    assert plot["executionID"] == "test_execution"
    assert plot["type"] == "line"
    assert plot["data"]["entry"] == 1


def test_add_plot(setup: Tuple[BrainLib, FlaskClient]):
    """Tests adding a plot"""
    instance, client = setup
    client.post(
        "/api/plots",
        json={
            "executionID": "test_execution",
            "name": "test_plot",
            "type": "line",
            "data": {"entry": 1},
        },
    )
    assert len(instance.plots) == 1
    plot = next(iter(instance.plots.values()))
    assert plot.executionID == "test_execution"
    assert plot.type == "line"
    assert len(plot.data) == 1
    assert plot.data["entry"] == 1
    assert plot.name == "test_plot"


def test_update_plot(setup: Tuple[BrainLib, FlaskClient]):
    """Tests getting a plot by id"""
    instance, client = setup
    instance.plots["test_plot"] = PlotDTO(
        "test_plot", "x", "x", {"entry": 1}, id="test_plot"
    )
    client.put(
        "/api/plots/test_plot",
        json={
            "executionID": "test_execution",
            "name": "test_update",
            "type": "line",
            "data": {"entry": 1},
        },
    )
    assert len(instance.plots) == 1
    plot = next(iter(instance.plots.values()))
    assert plot.executionID == "test_execution"
    assert plot.type == "line"
    assert len(plot.data) == 1
    assert plot.data["entry"] == 1
    assert plot.name == "test_update"


def test_delete_plot(setup: Tuple[BrainLib, FlaskClient]):
    """Tests deleting a plot"""
    instance, client = setup
    instance.plots["test_plot"] = PlotDTO(
        "test_plot", "test_execution", "line", {"entry": 1}, id="test_plot"
    )
    client.delete("/api/plots/test_plot")
    assert len(instance.plots) == 0
