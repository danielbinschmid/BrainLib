from .select_split_state import SelectSplitState
from brainlib.pipeline import Node, InputAdapter, MetaNode
from typing import Optional


class ParsedNode:
    """Parsed Node with associated split and select markers"""

    node: Node
    """The underlying node which defines Connections and Adapters"""
    meta_node: MetaNode
    """The associated MetaNode containing this Node"""
    primary_input_adapter: Optional[InputAdapter]
    """The primary input adapter"""
    select_split_state: SelectSplitState
    """Contains select and split markers"""

    def __init__(
        self,
        node: Node,
        meta_node: MetaNode,
        primary_input_adapter: Optional[InputAdapter],
    ):
        """Creates a new ParsedNode

        Creates a new SelectSplitState

        Args:
            node: The underlying Node
            meta_node: The MetaNode which contains this Node
            primary_input_adapter: The first reached and therefore primary input adapter
                None if none exists (input nodes)
        """
        self.node = node
        self.meta_node = meta_node
        self.primary_input_adapter = primary_input_adapter
        self.select_split_state = SelectSplitState()
