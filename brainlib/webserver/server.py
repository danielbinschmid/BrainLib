from __future__ import annotations

import uuid

from flask import Flask, make_response, jsonify, request
from flask.json import JSONEncoder
import brainlib
from typing import Any
from enum import Enum
from .dtos import (
    NodeSchemaDTO,
    PipelineValidationResultDTO,
    PipelineValidationErrorDTO,
    MetaPipelineSummaryDTO,
    MetaPipelineDTO,
    PipelineExecutionStatusDTO,
    DataFrameDTO,
    PipelineExecutionDTO,
    MetaPipelineConfigSchemaDTO,
    PipelineExecutionInputDTO,
    PlotInputDTO,
    PlotDTO,
)
from ..pipeline import MetaPipeline
from ..pipeline.constraints import ParsedPipeline
from weakref import WeakKeyDictionary
import dacite


class EnumJSONEncoder(JSONEncoder):
    """Custom JSON encoder, that can also handle Enums with string values"""

    def default(self, o: Any) -> Any:
        if isinstance(o, Enum):
            return o.value
        else:
            return super().default(o)


class BrainLibServer:
    """HTTP Server which serves api and web UI

    Serves the statically built webui and provides
    all api functionality.
    """

    app: Flask
    """Flask instance used as webserver"""
    pipeline_validations: WeakKeyDictionary[MetaPipeline, PipelineValidationResultDTO]
    """Cached PipelineValidations"""

    def __init__(self, instance: brainlib.BrainLib):
        """Creates a new BrainLibServer

        Args:
            instance: the associated BrainLib instance
        """

        self.pipeline_validations = WeakKeyDictionary()
        app = Flask(__name__, static_folder="static", static_url_path="/")
        app.json_encoder = EnumJSONEncoder
        self.app = app

        @app.route("/")
        def root():
            """Serves index.html on root"""

            return app.send_static_file("index.html")

        @app.route("/api/node-schemas", methods=["GET"])
        def get_node_schemas():
            """Gets the id of all NodeSchemas"""

            return {"array": list(instance.node_schemas.keys())}

        @app.route("/api/node-schemas/<node_schema_id>", methods=["GET"])
        def get_node_schema(node_schema_id: str):
            """Gets a specific NodeSchema by id

            Args:
                node_schema_id: The id of the NodeSchema to get
            """

            if node_schema_id not in instance.node_schemas:
                return make_response("node-schema with requested id was not found", 404)
            else:
                node_schema = instance.node_schemas[node_schema_id]
                return jsonify(NodeSchemaDTO.from_node_schema(node_schema))

        @app.route("/api/meta-pipelines", methods=["GET"])
        def get_pipelines():
            """Gets a summary of all MetaPipelines"""

            return {
                "array": [
                    MetaPipelineSummaryDTO(
                        id=pipeline.id,
                        description=pipeline.description,
                        validationResult=self.get_validation_result(pipeline),
                    )
                    for pipeline in reversed(instance.pipelines.values())
                ]
            }

        @app.route("/api/meta-pipelines", methods=["POST"])
        def add_pipeline():
            """Adds a MetaPipeline with a specific id"""
            meta_pipeline_dto: MetaPipelineDTO
            try:
                meta_pipeline_dto = dacite.from_dict(
                    MetaPipelineDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid MetaPipeline", 400)
            meta_pipeline_id = meta_pipeline_dto.id
            if meta_pipeline_id in instance.pipelines:
                return make_response(
                    "there is already a MetaPipeline with the specified id", 400
                )
            meta_pipeline = meta_pipeline_dto.to_meta_pipeline(instance.node_schemas)
            instance.pipelines[meta_pipeline_id] = meta_pipeline
            return make_response("", 201)

        @app.route("/api/meta-pipelines/<meta_pipeline_id>", methods=["GET"])
        def get_pipeline(meta_pipeline_id: str):
            """Gets a MetaPipeline by id

            Args:
                meta_pipeline_id: The id of the MetaPipeline to get
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            else:
                pipeline = instance.pipelines[meta_pipeline_id]
                return jsonify(MetaPipelineDTO.from_meta_pipeline(pipeline))

        @app.route("/api/meta-pipelines/<meta_pipeline_id>/id-status", methods=["GET"])
        def get_pipeline_id_status(meta_pipeline_id: str):
            """Gets the status of this MetaPipeline id

            Args:
                meta_pipeline_id: the id where to check the status
            """
            return {"available": meta_pipeline_id not in instance.pipelines}

        @app.route("/api/meta-pipelines/<meta_pipeline_id>", methods=["PUT"])
        def update_pipeline(meta_pipeline_id: str):
            """Updates / replaces the MetaPipeline with the specific id

            Can also update the id

            Args:
                meta_pipeline_id: The id of the MetaPipeline to update
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            meta_pipeline_dto: MetaPipelineDTO
            try:
                meta_pipeline_dto = dacite.from_dict(
                    MetaPipelineDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid MetaPipeline", 400)
            if (
                meta_pipeline_dto.id != meta_pipeline_id
                and meta_pipeline_dto.id in instance.pipelines
            ):
                return make_response("new id already in use", 400)
            meta_pipeline = meta_pipeline_dto.to_meta_pipeline(instance.node_schemas)
            instance.pipelines.pop(meta_pipeline_id)
            instance.pipelines[meta_pipeline.id] = meta_pipeline
            return jsonify(request.json)

        @app.route("/api/meta-pipelines/<meta_pipeline_id>", methods=["DELETE"])
        def delete_pipeline(meta_pipeline_id: str):
            """Deletes the MetaPipeline with the specified id

            Returns the deleted MetaPipeline

            Args:
                meta_pipeline_id: The id of the MetaPipeline to delete
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            meta_pipeline = instance.pipelines.pop(meta_pipeline_id)
            meta_pipeline_dto = MetaPipelineDTO.from_meta_pipeline(meta_pipeline)
            return jsonify(meta_pipeline_dto)

        @app.route("/api/validation", methods=["POST"])
        def validate_pipeline():
            """Validates a MetaPipeline"""

            meta_pipeline_dto: MetaPipelineDTO
            try:
                meta_pipeline_dto = dacite.from_dict(
                    MetaPipelineDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid MetaPipeline", 400)
            meta_pipeline = meta_pipeline_dto.to_meta_pipeline(instance.node_schemas)
            validation_result = self.get_validation_result(meta_pipeline, True)
            return jsonify(validation_result)

        @app.route(
            "/api/meta-pipelines/<meta_pipeline_id>/validation", methods=["POST"]
        )
        def validate_pipeline_by_id(meta_pipeline_id: str):
            """Validates the MetaPipeline associated with the given id

            Args:
                meta_pipeline_id: The id of the MetaPipeline to revalidate
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            validation_result = self.get_validation_result(
                instance.pipelines[meta_pipeline_id], True
            )
            return jsonify(validation_result)

        @app.route("/api/meta-pipelines/<meta_pipeline_id>/executions", methods=["GET"])
        def get_pipeline_executions_by_pipeline(meta_pipeline_id: str):
            """Gets all PipelineExecutions associated with a specific MetaPipeline

            Args:
                meta_pipeline_id: The id of the executed MetaPipeline
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            return {
                "array": [
                    PipelineExecutionStatusDTO.from_pipeline_execution(
                        pipeline_execution
                    )
                    for pipeline_execution in reversed(
                        instance.pipeline_executions.values()
                    )
                    if pipeline_execution.pipeline.id == meta_pipeline_id
                ]
            }

        @app.route(
            "/api/meta-pipelines/<meta_pipeline_id>/executions", methods=["POST"]
        )
        def execute_pipeline(meta_pipeline_id: str):
            """Gets all PipelineExecutions associated with a specific MetaPipeline

            Args:
                meta_pipeline_id: The id of the executed MetaPipeline
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            meta_pipeline = instance.pipelines[meta_pipeline_id]
            pipeline_execution_input_dto: PipelineExecutionInputDTO
            try:
                pipeline_execution_input_dto = dacite.from_dict(
                    PipelineExecutionInputDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid PipelineExecutionInputDTO", 400)

            pipeline_execution_id = pipeline_execution_input_dto.id
            if pipeline_execution_id in instance.pipeline_executions:
                return make_response(
                    "there is already a PipelineExecution with the specified id", 400
                )

            pipeline_execution = instance.execute_pipeline(
                pipeline_execution_input_dto.id,
                pipeline_execution_input_dto.config.to_meta_pipeline_config_set(
                    meta_pipeline
                ),
                None,
                False,
            )
            return {"id": pipeline_execution.id}

        @app.route(
            "/api/meta-pipelines/<meta_pipeline_id>/config-schema", methods=["GET"]
        )
        def get_config_schema(meta_pipeline_id: str):
            """Gets the ConfigSchema of a specific MetaPipeline

            Args:
                meta_pipeline_id: The id of the MetaPipeline
            """

            if meta_pipeline_id not in instance.pipelines:
                return make_response(
                    "meta-pipeline with requested id was not found", 404
                )
            config_schema = (
                MetaPipelineConfigSchemaDTO.from_meta_pipeline_config_schema(
                    instance.pipelines[meta_pipeline_id].config_schema
                )
            )
            return jsonify(config_schema)

        @app.route("/api/pipeline-executions", methods=["GET"])
        def get_pipeline_executions():
            """Gets all current PipelineExecutions"""

            return {
                "array": [
                    PipelineExecutionStatusDTO.from_pipeline_execution(
                        pipeline_execution
                    )
                    for pipeline_execution in reversed(
                        instance.pipeline_executions.values()
                    )
                ]
            }

        @app.route("/api/pipeline-executions/<execution_id>", methods=["GET"])
        def get_execution_status(execution_id: str):
            """Gets a PipelineExecution by id

            Args:
                execution_id: The id of the execution to get
            """

            if execution_id not in instance.pipeline_executions:
                return make_response(
                    "pipeline-execution with requested id was not found", 404
                )
            else:
                execution_response = PipelineExecutionDTO.from_pipeline_execution(
                    instance.pipeline_executions[execution_id]
                )
                return jsonify(execution_response)

        @app.route("/api/pipeline-executions/<execution_id>/id-status", methods=["GET"])
        def get_execution_id_status(execution_id: str):
            """Gets the status of this PipelineExecution id

            Args:
                execution_id: the id where to check the status
            """
            return {"available": execution_id not in instance.pipeline_executions}

        @app.route("/api/data-frames/<data_frame_id>", methods=["GET"])
        def get_data_frame(data_frame_id: str):
            """Gets a DataFrame by id

            Args:
                data_frame_id: The id of the DataFrame to get
            """

            if (
                data_frame_id not in instance.pipeline_executions
                or instance.pipeline_executions[data_frame_id].result is None
            ):
                return make_response("data-frame with requested id was not found", 404)
            pipeline_execution = instance.pipeline_executions[data_frame_id]
            dataframe = DataFrameDTO.from_meta_pipeline_results(
                data_frame_id,
                pipeline_execution.result,
                instance.config.profiling_prefixes,
            )
            return jsonify(dataframe)

        @app.route("/api/plots", methods=["GET"])
        def get_plots():
            """Gets all plots"""

            return {"array": list(reversed(instance.plots.values()))}

        @app.route("/api/plots", methods=["POST"])
        def add_plot():
            """Adds a plot"""

            plot_input_dto: PlotInputDTO
            try:
                plot_input_dto = dacite.from_dict(
                    PlotInputDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid PlotInputDTO", 400)

            plot_id = uuid.uuid4().hex
            instance.plots[plot_id] = PlotDTO(
                id=plot_id,
                type=plot_input_dto.type,
                executionID=plot_input_dto.executionID,
                data=plot_input_dto.data,
            )
            return make_response("", 201)

        @app.route("/api/plots/<plot_id>", methods=["GET"])
        def get_plot(plot_id: str):
            """Get a plot by id

            Args:
                plot_id: the id of the plot to get
            """

            if plot_id not in instance.plots:
                return make_response("plots with requested id was not found", 404)
            else:
                plot = instance.plots[plot_id]
                return jsonify(plot)

        @app.route("/api/plots/<plot_id>", methods=["PUT"])
        def update_plot(plot_id: str):
            """Updates / replaces the plot with the specified id

            Args:
                plot_id: The id of the plot to update
            """

            if plot_id not in instance.plots:
                return make_response("plot with requested id was not found", 404)
            plot_input_dto: PlotInputDTO
            try:
                plot_input_dto = dacite.from_dict(
                    PlotInputDTO, request.json, dacite.Config(cast=[Enum])
                )
            except dacite.DaciteError:
                return make_response("invalid PlotInputDTO", 400)

            instance.plots[plot_id] = PlotDTO(
                id=plot_id,
                type=plot_input_dto.type,
                executionID=plot_input_dto.executionID,
                data=plot_input_dto.data,
            )
            return jsonify(instance.plots[plot_id])

        @app.route("/api/plots/<plot_id>", methods=["DELETE"])
        def delete_plot(plot_id: str):
            """Deletes the plot with the specified id

            Args:
                plot_id: The id of the plot to delete
            """

            if plot_id not in instance.plots:
                return make_response("plot with requested id was not found", 404)
            plot = instance.plots.pop(plot_id)
            return jsonify(plot)

    def get_validation_result(
        self, pipeline: MetaPipeline, force_recalculation: bool = False
    ) -> PipelineValidationResultDTO:
        """Gets a validation result for a MetaPipeline

        Calculates and caches it if not available or recalculation is forced,
        otherwise a cached result is used

        Args:
            pipeline: The MetaPipeline to validate
            force_recalculation: If true, the MetaPipeline is revalidated, even if a cached result is available

        Returns:
            The validation result
        """

        if force_recalculation or pipeline not in self.pipeline_validations:
            parsed_pipeline = ParsedPipeline(pipeline)
            if len(parsed_pipeline.constraint_errors) > 0:
                validation_error = parsed_pipeline.constraint_errors[0]
            elif len(parsed_pipeline.typing_errors) > 0:
                validation_error = parsed_pipeline.typing_errors[0]
            else:
                validation_error = None
            validation_result = PipelineValidationResultDTO(
                validationResult=validation_error is None,
                pipelineValidationError=PipelineValidationErrorDTO.from_pipeline_parse_error(
                    validation_error, pipeline
                )
                if validation_error is not None
                else None,
            )
            self.pipeline_validations[pipeline] = validation_result
        return self.pipeline_validations[pipeline]
