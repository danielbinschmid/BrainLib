from __future__ import annotations
from typing import List, Dict, Optional
from .node_schema import NodeSchema
from .property import OutputProperty, InputProperty
import brainlib.pipeline.adapter as pipeline_adapter
import brainlib.pipeline.meta_node as pipeline_meta_node


class Node:
    """Describes one specific step in the pipeline.

    Is always related to a NodeSchema. Has 0..* OutputAdapter and 0..* InputAdapter.
    The properties of an OutputAdapter are generated from the input_variables and output_variables
    from NodeSchema. Task creation is done through the related NodeSchema.
    """

    name: str
    """Name of the Node."""
    schema: NodeSchema
    """Related NodeSchema."""
    input_adapter: List[pipeline_adapter.InputAdapter]
    """List of input adapter appended to the Node."""
    output_adapter: Dict[Optional[str], pipeline_adapter.OutputAdapter]
    """Dictionary of output adapter appended to the Node. Keys are the select cases."""
    meta_node: Optional[pipeline_meta_node.MetaNode]
    """The meta descriptor of the node."""

    def __init__(
        self,
        name: str,
        schema: NodeSchema,
        meta_node: Optional[pipeline_meta_node.MetaNode] = None,
    ):
        """Creates a new Node instance.

        Output adapters are instantly generated from the node scheme. An empty list of input adapter is generated.

        Args:
            schema: The node schema of the node from which the properties of the output and input adapters are
                generated.
            name: The name of the node.
        """
        self.meta_node = meta_node
        self.name = name
        self.schema = schema
        self.input_adapter = []

        # create output properties from output variables in NodeSchema
        self.output_adapter = {}
        if not any(
            len(schema.output_variables[case]) == 0 for case in schema.output_variables
        ):
            for output_variable_entry in schema.output_variables:
                output_properties = [
                    OutputProperty(var)
                    for var in schema.output_variables[output_variable_entry]
                ]
                new_adapter = pipeline_adapter.OutputAdapter(
                    output_properties, output_variable_entry
                )
                new_adapter.node = self
                self.output_adapter[output_variable_entry] = new_adapter

    @property
    def cases(self) -> List[Optional[str]]:
        """Returns the select cases of the Node."""
        return self.schema.cases

    def create_input_adapter(self) -> pipeline_adapter.InputAdapter:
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
        new_adapter = pipeline_adapter.InputAdapter(properties=input_properties)
        new_adapter.node = self
        self.input_adapter.append(new_adapter)
        return new_adapter
