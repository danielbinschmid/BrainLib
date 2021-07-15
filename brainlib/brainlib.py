from typing import Optional, NoReturn, List
from gevent.pywsgi import WSGIServer
from flask import Flask
from threading import Thread
from .config import Config
import brainlib.webserver


class BrainLib:
    """Instance of the BrainLib framework

    Main instance class of the BrainLib framework.
    Can be started with a configuration.
    Starts the Webserver if wanted.
    """

    _config: Config
    """The config of this BrainLib intance"""
    _server: brainlib.webserver.BrainLibServer = None
    """The server used to serve the website"""

    def __init__(self, config: Optional[Config] = None):
        """Creates a new BrainLib instance

        Args:
            config: The config of this instance, defaults to Config()
        """
        self._config = config or Config()
        self._server = brainlib.webserver.BrainLibServer(self)
        if self._config.start_webserver:
            self.start_webserver(False)

    def start_webserver(self, blocking: bool = True) -> NoReturn:
        """Starts the Webserver

        Args:
            blocking: if True, the webserver ist started blocking, otherwise it is started as daemon thread
        """

        if blocking:
            _start_webserver(self._config.host, self._config.port, self._server.app)
        else:
            thread = Thread(
                target=_start_webserver,
                args=(self._config.host, self._config.port, self._server.app),
            )
            thread.daemon = True
            thread.start()


def _start_webserver(host: str, port: int, app: Flask) -> NoReturn:
    """Starts the webserver

    Starts the webserver using a gevent WSGIServer

    Args:
        host: The host on which the server is started
        port: The port on which the server ist started
        app: the Flask instance to start
    """
    http_server = WSGIServer((host, port), app, log=None)
    http_server.serve_forever()
