from __future__ import annotations
from flask import Flask
import brainlib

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
        app = Flask(__name__, static_folder = "static", static_url_path = "/")
        self.app = app

        @app.route("/")
        def root():
            """Serves index.html on root"""
            return app.send_static_file("index.html")


