from __future__ import annotations
from typing import Optional, Dict, Callable, List
from gevent.pywsgi import WSGIServer
from flask import Flask
from threading import Thread
from .config import Config
import brainlib.webserver
from brainlib.webserver.server import EnumJSONEncoder
from .pipeline import (
    NodeSchema,
    MetaPipeline,
    MetaPipelineConfigSetLike,
    generate_node_schema,
    default_node_schema,
)
from .pipeline.constraints import ParsedPipeline
from .pipeline.execution import PipelineExecution, PipelineExecutor
from .pipeline.execution.pipeline_execution import execute_pipeline
from .webserver.dtos import PlotDTO, MetaPipelineDTO
import json
from dataclasses import asdict
import dacite
from enum import Enum


class BrainLib:
    """Instance of the BrainLib framework

    Main instance class of the BrainLib framework.
    Can be started with a configuration.
    Starts the Webserver if wanted.
    """

    config: Config
    """The config of this BrainLib instance"""
    _server: brainlib.webserver.BrainLibServer = None
    """The server used to serve the website"""

    node_schemas: Dict[str, NodeSchema]
    """Registered NodeSchemas, used by api"""
    pipelines: Dict[str, MetaPipeline]
    """Registered MetaPipelines, used by api"""
    pipeline_executions: Dict[str, PipelineExecution]
    """Executions of registered pipelines"""
    plots: Dict[str, PlotDTO]
    """All plots of the frontend"""

    def __init__(self, config: Optional[Config] = None):
        """Creates a new BrainLib instance

        Args:
            config: The config of this instance, defaults to Config()
        """
        self.config = config or Config()
        self._server = brainlib.webserver.BrainLibServer(self)
        if self.config.start_webserver:
            self.start_webserver(False)
        self.node_schemas = {}
        self.pipelines = {}
        self.pipeline_executions = {}
        self.plots = {}
        self.register_node_schema(default_node_schema)

    def start_webserver(self, blocking: bool = True) -> None:
        """Starts the Webserver

        Args:
            blocking: if True, the webserver is started blocking, otherwise it is started as daemon thread
        """

        if blocking:
            _start_webserver(
                self.config.host,
                self.config.port,
                self._server.app,
                self.config.log_webserver,
            )
        else:
            thread = Thread(
                target=_start_webserver,
                args=(
                    self.config.host,
                    self.config.port,
                    self._server.app,
                    self.config.log_webserver,
                ),
            )
            thread.daemon = True
            thread.start()

    def register_node_schema(self, node_schema: NodeSchema) -> None:
        """Registers a NodeSchema

        Args:
            node_schema: The NodeSchema to register
        """

        self.node_schemas[node_schema.id] = node_schema

    def register_pipeline(self, pipeline: MetaPipeline) -> None:
        """Registers a MetaPipeline

        Args:
            pipeline: The MetaPipeline to register
        """

        self.pipelines[pipeline.id] = pipeline

    def execute_pipeline(
        self,
        id_: str,
        config_set: MetaPipelineConfigSetLike,
        executor: Optional[PipelineExecutor] = None,
        blocking: bool = True,
    ) -> PipelineExecution:
        """Executes the MetaPipeline associated with config_set and returns the execution

        Args:
            id_: The id of the execution
            config_set: Defines the MetaPipeline to execute and config parameters
            executor: PipelineExecutor used to execute MetaPipeline, defaults to executor defined
                by config
            blocking: If true, this method returns after the pipeline has been executed, defaults to True

        Returns:
            The PipelineExecution created after calling this method. Note that if blocking is False,
            the results may not be available yet

        Raises:
            Exception: If the ParsedPipeline has errors
            ExecutionFailedException if a task fails executing
        """

        executor = executor or self.config.default_executor
        meta_pipeline_config_set = config_set.to_meta_pipeline_config_set()
        execution = PipelineExecution(id_, meta_pipeline_config_set)
        self.pipeline_executions[execution.id] = execution
        parsed_pipeline = ParsedPipeline(meta_pipeline_config_set.pipeline)
        if blocking:
            execute_pipeline(executor, execution, parsed_pipeline, self.config)
        else:
            thread = Thread(
                target=execute_pipeline,
                args=(executor, execution, parsed_pipeline, self.config),
            )
            thread.daemon = True
            thread.start()
        return execution

    def export_pipelines(self) -> str:
        """Exports the pipeline as JSON

        Returns:
            A string representation of all registered pipelines
        """
        pipeline_dtos = [
            asdict(MetaPipelineDTO.from_meta_pipeline(pipeline))
            for pipeline in self.pipelines.values()
        ]
        return json.dumps(pipeline_dtos, cls=EnumJSONEncoder)

    def import_pipelines(self, pipelines: str) -> None:
        """Imports all pipelines from a JSON

        Args:
            A list of pipelines in parsed state
        """
        pipeline_dtos = json.loads(pipelines)
        assert isinstance(pipeline_dtos, list)
        for meta_pipeline_json in pipeline_dtos:
            meta_pipeline_dto = dacite.from_dict(
                MetaPipelineDTO, meta_pipeline_json, dacite.Config(cast=[Enum])
            )
            self.register_pipeline(
                meta_pipeline_dto.to_meta_pipeline(self.node_schemas)
            )

    def generate_node_schema(self, func: Callable) -> NodeSchema:
        """Function decorator to convert a function into a RawNodeSchema.

        Also registers the generated NodeSchema

        Args:
            func: The function to be converted.
        Returns:
            A class (RawNodeSchema) which is a subclass of NodeSchema including the function
            the task will carry out.
        Restrictions:
        - needs to be at top level of file and not nested into any functions or classes
        """
        node_schema = generate_node_schema(func)
        self.register_node_schema(node_schema)
        return node_schema

    def get_pipeline_executions(
        self, meta_pipeline: MetaPipeline
    ) -> List[PipelineExecution]:
        """Gets all Executions of a specific pipeline

        Args:
            meta_pipeline: The MetaPipeline to get executions from

        Returns:
            A list with all executions of the specified MetaPipeline
        """
        return [
            execution
            for execution in self.pipeline_executions.values()
            if execution.pipeline == meta_pipeline
        ]


def _start_webserver(host: str, port: int, app: Flask, log: bool) -> None:
    """Starts the webserver

    Starts the webserver using a gevent WSGIServer

    Args:
        host: The host on which the server is started
        port: The port on which the server is started
        app: the Flask instance to start
    """
    http_server = (
        WSGIServer((host, port), app)
        if log
        else WSGIServer((host, port), app, log=None)
    )
    http_server.serve_forever()
