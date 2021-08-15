from __future__ import annotations
from flask import Flask, make_response, jsonify
from flask.json import JSONEncoder
import brainlib
from typing import Any
from enum import Enum
from .dtos import NodeSchemaDTO


class EnumJSONEncoder(JSONEncoder):
    """Custom JSON encoder, that can also handle Enums with string values"""

    def default(self, o: Any) -> Any:
        if isinstance(o, Enum):
            return o.value
        else:
            return super().default(o)


class TestEnum(Enum):
    A = "Test"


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
        app.json_encoder = EnumJSONEncoder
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
                return jsonify(NodeSchemaDTO.from_node_schema(node_schema))

        @app.route("/api/meta-pipelines", methods=["POST"])
        def add_pipeline():
            pass
