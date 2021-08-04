from brainlib.pipeline import *
from typing import List, Dict, Optional



class CustomTask(Task):
    """Custom task implementation for test purposes."""

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(self, input_properties: List[int]):
        print(input_properties)


class CustomSchema(NodeSchema):
    """Custom node schema implementation for test purposes."""

    def __init__(
        self,
        output_variables: Dict[Optional[str], List[Variable]],
        input_variables: List[Variable],
    ):
        super().__init__(output_variables, input_variables)

    def create_task(self, node: Node, result_acceptor: ResultAcceptor):
        return CustomTask(node, result_acceptor)
