from brainlib import *
from brainlib.pipeline import *
import random

from brainlib.pipeline import ResultAcceptor

instance = BrainLib(Config(start_webserver=False, log_webserver=True, host="0.0.0.0"))


instance.start_webserver()
