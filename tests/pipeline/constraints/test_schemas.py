from brainlib.pipeline import NodeSchema, Node
from typing import List


class DefaultSchema(NodeSchema):
    def create_task(self, node: Node):
        pass


schema_registry = {}
types = {
    "int": {"x": int},
    "2int": {"x": int, "y": int},
    "list": {"list": List[int]},
    "intlist": {"x": int, "list": List[int]},
}
input_types = {**types, **{"none": {}}}
cases = {"1": [None], "2": [None, "case1"]}

schemas: List[NodeSchema] = []
for input_name, input_type in input_types.items():
    schemas.append(
        DefaultSchema(
            f"{input_name}_none_none", input_variables=input_type, output_variables={}
        )
    )
    for output_name, output_type in types.items():
        for case_name, case in cases.items():
            schemas.append(
                DefaultSchema(
                    f"{input_name}_{output_name}_{case_name}",
                    input_variables=input_type,
                    output_variables={case_item: output_type for case_item in case},
                )
            )
for schema in schemas:
    schema_registry[schema.id] = schema
