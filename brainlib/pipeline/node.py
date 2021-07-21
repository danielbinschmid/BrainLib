from __future__ import annotations
from typing import List, Dict
from .node_schema import NodeSchema
from .property import OutputProperty, InputProperty
from .adapter import InputAdapter, OutputAdapter


class Node:
    """Describes one specific step in the pipeline.

    Is always related to a NodeSchema. Has 0..* OutputAdapter and 0..* InputAdapter.
    The properties of an OutputAdapter are generated from the input_variables and output_variables
    from NodeSchema. Task creation is done thru the related NodeSchema.
    """

    schema: NodeSchema
    """Related NodeSchema"""
    input_adapter: List[InputAdapter]
    """List of input adapter appended to the Node"""
    output_adapter: Dict[str, OutputAdapter]
    """Dictionary of output adapter appended to the Node. Keys are the select cases."""

    def __init__(self, schema: NodeSchema):
        """Creates a new Node instance.

        Output adapters are instantly generated from the node scheme. An empty list of input adapter is generated.

        Args:
            schema: The node schema of the node from which the properties of the output and input adapters are
                generated.
        """
        self.schema = schema
        self.input_adapter = []

        # create output properties from output variables in NodeSchema
        self.output_adapter = {}
        for output_variable_entry in schema.output_variables:
            output_properties = [
                OutputProperty(var)
                for var in schema.output_variables[output_variable_entry]
            ]
            self.output_adapter[output_variable_entry] = OutputAdapter(
                output_properties, output_variable_entry
            )

    def create_input_adapter(self):
        """
        Since by instantiation only OutputAdapter are generated, this method
        implements creation of an input adapter. It calls the input variable scheme provided by
        NodeSchema and appends a new InputAdapter to the input_adapter list.
        """

        if len(self.schema.input_variables) != 0:
            # create list of input properties from input variables in NodeSchema
            input_properties = []
            for input_variable in self.schema.input_variables:
                input_properties.append(InputProperty(variable=input_variable))
        else:
            # if NodeSchema has no input_variables, raise Exception
            raise ValueError("Can not create input adapter without input variables.")
        # create InputAdapter
        self.input_adapter.append(InputAdapter(properties=input_properties))
