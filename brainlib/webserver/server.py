from __future__ import annotations
from flask import Flask
import brainlib

class BrainLibServer:
    app: Flask

    def __init__(self, instance: brainlib.BrainLib):
        app = Flask(__name__, static_folder = "static", static_url_path = "/")
        self.app = app

        @app.route("/")
        def root():
            return app.send_static_file("index.html")


