from __future__ import annotations
from flask import Flask, make_response
import brainlib
from brainlib.pipeline import MetaPipeline
from typing import Any
import re


class BrainLibServer:
    """HTTP Server which serves api and web UI

    Serves the statically built webui and provides
    all api functionality.
    """

    app: Flask
    """Flask instance used as webserver"""

    def __init__(self, instance: brainlib.BrainLib):
        """Creates a new BrainLibServer

        Args:
            instance: the associated BrainLib instance
        """
        app = Flask(__name__, static_folder="static", static_url_path="/")
        self.app = app

        @app.route("/")
        def root():
            """Serves index.html on root"""
            return app.send_static_file("index.html")

        @app.route("/api/node-schemas", methods=["GET"])
        def get_node_schemas():
            return {"array": list(instance.node_schemas.keys())}

        @app.route("/api/node-schemas/<node_schema_id>", methods=["GET"])
        def get_node_schema(node_schema_id: str):
            if node_schema_id not in instance.node_schemas:
                return make_response("node-schema with requested id was not found", 404)
            else:
                node_schema = instance.node_schemas[node_schema_id]
                return {
                    "id": node_schema.id,
                    "inputVariables": {
                        variable.identifier: type_to_str(variable.var_type)
                        for variable in node_schema.input_variables
                    },
                    "outputVariables": {
                        case: {
                            variable.identifier: type_to_str(variable.var_type)
                            for variable in output_variables
                        }
                        for case, output_variables in node_schema.output_variables.items()
                    },
                }

        @app.route("/api/meta-pipelines", methods=["POST"])
        def add_pipeline():
            pass


def type_to_str(type_: Any) -> str:
    raw_str = str(type_)
    return re.sub(r"(<class\s*')|('>)|([a-zA-Z0-9_]+\.)", "", raw_str)


def parse_meta_pipeline(pipeline: Any) -> MetaPipeline:
    pass
