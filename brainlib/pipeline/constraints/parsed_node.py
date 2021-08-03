from .select_split_state import SelectSplitState
from brainlib.pipeline import Node, InputAdapter
from typing import Optional


class ParsedNode:
    """Parsed Node with associated split and select markers"""

    node: Node
    """The underlaying node which defines Connections and Adapters"""
    primary_input_adapter: Optional[InputAdapter]
    """The primary input adapter"""
    select_split_state: SelectSplitState
    """Contains select and split mrakers"""

    def __init__(self, node: Node, primary_input_adapter: Optional[InputAdapter]):
        """Creates a new ParsedNode

        Creates a new SelectSplitState

        Args:
            node: The underlaying node
            primary_input_adapter: The first reached and therefore primary input adapter
                None if none exists (input nodes)
        """
        self.node = node
        self.primary_input_adapter = primary_input_adapter
        self.select_split_state = SelectSplitState()
