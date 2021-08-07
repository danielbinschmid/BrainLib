from brainlib.pipeline import NodeSchema, Node, ResultAcceptor, Variable
from typing import List


class DefaultSchema(NodeSchema):
    def create_task(self, node: Node, result_acceptor: ResultAcceptor):
        pass


schema_registry = {}
types = {
    "int": [Variable("x", int)],
    "2int": [Variable("x", int), Variable("y", int)],
    "list": [Variable("list", List[int])],
    "intlist": [Variable("x", int), Variable("list", List[int])],
}
input_types = {**types, **{"none": []}}
cases = {"1": [None], "2": [None, "case1"]}

for input_name, input_type in input_types.items():
    schema_registry[f"{input_name}_none_none"] = DefaultSchema(
        input_variables=input_type, output_variables={}
    )
    for output_name, output_type in types.items():
        for case_name, case in cases.items():
            schema_registry[
                f"{input_name}_{output_name}_{case_name}"
            ] = DefaultSchema(
                input_variables=input_type,
                output_variables={case_item: output_type for case_item in case},
            )