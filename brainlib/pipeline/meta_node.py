from __future__ import annotations
from typing import Optional
from .node import Node
from .configuration.meta_node_config_schema import MetaNodeConfigSchema
from .meta_pipeline import MetaPipeline
from .adapter import OutputAdapter
from .property import OutputProperty


class MetaNode:
    """
    Bundle of Nodes.

    For its set of nodes it includes information about the configuration parameters.
    It is defined via a begin and an end Node. The rest of the set of Nodes can be determined recursively.
    The configuration is done via a configuration adapter, which is connected to only the Nodes within the MetaNode.
    """

    begin_node: Node
    """The first Node of the MetaNode"""
    end_node: Node
    """The last Node of the MetaNode"""
    config_schema: MetaNodeConfigSchema
    """The configuration schema of the MetaNode.
            Corresponds to the according configuration output adapter."""
    config_adapter: OutputAdapter
    """The configuration adapter, which distributes the configuration variables to the
            underlying nodes."""
    name: Optional[str]
    """Name of the MetaNode"""
    pipeline: Optional[MetaPipeline]
    """Corresponding MetaNode. Is specified when assigning the MetaNode
            to a MetaPipeline. See MetaPipeline"""

    def __init__(
        self,
        begin_node: Node,
        end_node: Node,
        config_schema: MetaNodeConfigSchema,
        name: Optional[str] = "",
    ):
        """Creates a new MetaNode instance.

        Args:
            begin_node: The first node of the meta node
            end_node: The end node of the meta node
            config_schema: The configuration schema of the meta node.
            name: Optional identifier of the meta node which can be used for display purposes of the UI.
        """
        self.begin_node = begin_node
        self.end_node = end_node
        self.name = name
        self.config_schema = config_schema
        # TODO: create node
        self.config_adapter = OutputAdapter(
            properties=[
                OutputProperty(config_schema.config_params[config_param_key].variable)
                for config_param_key in config_schema.config_params
            ],
            case=None,
        )
