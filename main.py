from brainlib import BrainLib, Config
from brainlib.pipeline import (
    MetaPipeline,
)
import random

instance = BrainLib(Config(start_webserver=False, log_webserver=True))


@instance.generate_node_schema
def random_number() -> int:
    return random.randint(0, 100)


@instance.generate_node_schema
def int_sum(x: int, y: int) -> int:
    return x + y


for i in range(100):
    pipeline = MetaPipeline(f"test {i}", [], "my test pipeline")
    instance.register_pipeline(pipeline)


instance.start_webserver()
