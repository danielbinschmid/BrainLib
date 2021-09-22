from brainlib.pipeline import *
from typing import List, Dict, Optional, Type


class CustomTask(Task):
    """Custom task implementation for test purposes."""

    def __init__(self, node: Node):
        super().__init__(node)

    def run(self, input_properties: List[int], result_acceptor: ResultAcceptor):
        print(input_properties)


class CustomSchema(NodeSchema):
    """Custom node schema implementation for test purposes."""

    def __init__(
        self,
        id_: str,
        output_variables: Dict[Optional[str], Dict[str, Type]],
        input_variables: Dict[str, Type],
    ):
        super().__init__(id_, output_variables, input_variables)

    def create_task(self, node: Node):
        return CustomTask(node)
