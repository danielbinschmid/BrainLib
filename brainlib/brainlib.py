from typing import Optional, Dict, Callable
from gevent.pywsgi import WSGIServer
from flask import Flask
from threading import Thread
from .config import Config
import brainlib.webserver
from .pipeline import (
    NodeSchema,
    MetaPipeline,
    MetaPipelineConfigSet,
    task_decorator,
    default_node_schema,
)
from .pipeline.constraints import ParsedPipeline
from .pipeline.execution import PipelineExecution, PipelineExecutor
import uuid
from .pipeline.execution.pipeline_execution import execute_pipeline


class BrainLib:
    """Instance of the BrainLib framework

    Main instance class of the BrainLib framework.
    Can be started with a configuration.
    Starts the Webserver if wanted.
    """

    _config: Config
    """The config of this BrainLib instance"""
    _server: brainlib.webserver.BrainLibServer = None
    """The server used to serve the website"""

    node_schemas: Dict[str, NodeSchema]
    """Registered NodeSchemas, used by api"""
    pipelines: Dict[str, MetaPipeline]
    """Registered MetaPipelines, used by api"""
    pipeline_executions: Dict[str, PipelineExecution]
    """Executions of registered pipelines"""

    def __init__(self, config: Optional[Config] = None):
        """Creates a new BrainLib instance

        Args:
            config: The config of this instance, defaults to Config()
        """
        self._config = config or Config()
        self._server = brainlib.webserver.BrainLibServer(self)
        if self._config.start_webserver:
            self.start_webserver(False)
        self.node_schemas = {}
        self.pipelines = {}
        self.pipeline_executions = {}
        self.register_node_schema(default_node_schema)

    def start_webserver(self, blocking: bool = True) -> None:
        """Starts the Webserver

        Args:
            blocking: if True, the webserver is started blocking, otherwise it is started as daemon thread
        """

        if blocking:
            _start_webserver(
                self._config.host,
                self._config.port,
                self._server.app,
                self._config.log_webserver,
            )
        else:
            thread = Thread(
                target=_start_webserver,
                args=(self._config.host, self._config.port, self._server.app),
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
        config_set: MetaPipelineConfigSet,
        executor: Optional[PipelineExecutor] = None,
        blocking: bool = True,
    ) -> PipelineExecution:
        """Executes the MetaPipeline associated with config_set and returns the execution

        Args:
            config_set: Defines the MetaPipeline to execute and config parameters
            executor: PipelineExecutor used to execute MetaPipeline, defaults to executor defined
                by config
            blocking: If true, this method returns after the pipeline has been executed, defaults to True

        Returns:
            The PipelineExecution created after calling this method. Note that if blocking is False,
            the results may not be available yet

        Raises:
            Exception: If the ParsedPipeline has errors
        """

        executor = executor or self._config.default_executor
        execution = PipelineExecution(uuid.uuid4().hex, config_set)
        self.pipeline_executions[execution.id] = execution
        parsed_pipeline = ParsedPipeline(config_set.pipeline)
        if blocking:
            execute_pipeline(executor, execution, parsed_pipeline, self._config)
        else:
            thread = Thread(
                target=execute_pipeline,
                args=(executor, execution, parsed_pipeline, self._config),
            )
            thread.daemon = True
            thread.start()
        return execution

    def task_decorator(self, func: Callable):
        """Function decorator to convert a function to a TaskExtended class.

        Also registers the NodeSchema

        Args:
            func: The function to be converted.

        Returns: A class (TaskFromFunction) which implements the abstract class TaskExtended.

        Rules:
        - Iterable objects must be annotated
        - No annotation will be handled as Any annotation
        - Every annotation given is interpreted as the type of the variable
        - Using this decorator only one output adapter (the default one) is possible
        - Don't use assert within the function.

        Restrictions:
        - only one output adapter with default case is possible
        - no profiling results can be intercepted
        """
        task_class = task_decorator(func)
        self.register_node_schema(task_class.get_node_schema())
        return task_class


def _start_webserver(host: str, port: int, app: Flask, log: bool) -> None:
    """Starts the webserver

    Starts the webserver using a gevent WSGIServer

    Args:
        host: The host on which the server is started
        port: The port on which the server ist started
        app: the Flask instance to start
    """
    http_server = (
        WSGIServer((host, port), app)
        if log
        else WSGIServer((host, port), app, log=None)
    )
    http_server.serve_forever()
