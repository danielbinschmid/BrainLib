from typing import Optional, NoReturn, List
from gevent.pywsgi import WSGIServer
from flask import Flask
from threading import Thread
from .config import Config
import brainlib.webserver
from brainlib.demo import Execution


class BrainLib:
    """Instance of the BrainLib framework

    Main instance class of the BrainLib framework.
    Can be started with a configuration.
    Starts the Webserver if wanted.
    """

    _config: Config
    _server: brainlib.webserver.BrainLibServer = None
    """The config of this BrainLib intance"""
    executions: List[Execution]

    def __init__(self, config: Optional[Config] = None):
        self._config = config or Config()
        self._server = brainlib.webserver.BrainLibServer(self)
        self.executions = []
        if self._config.start_webserver:
            self.start_webserver(False)
            

    def start_webserver(self, blocking: bool = True):
        """Starts the Webserver

        Args:
            blocking: if True, the webserver ist started blocking, otherwise it is 
                started as daemon thread
        """

        if blocking:
            _start_webserver(self._config.host, self._config.port, self._server.app)
        else:
            thread = Thread(target = _start_webserver, args = (self._config.host, self._config.port, self._server.app))
            thread.daemon = True
            thread.start()


def _start_webserver(host: str, port: int, app: Flask) -> NoReturn:
    http_server = WSGIServer((host, port), app, log=None)
    http_server.serve_forever()
