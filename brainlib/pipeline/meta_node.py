from __future__ import annotations
from typing import Optional
from .configuration.meta_node_config_schema import MetaNodeConfigSchema
from .property import OutputProperty
import brainlib.pipeline.node as pipeline_node
import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
import brainlib.pipeline.adapter as pipeline_adapter
import brainlib.pipeline.node_schema as pipeline_node_schema
import copy
import brainlib.pipeline.task as pipeline_task

class MetaNode:
    """
    Bundle of Nodes.

    For its set of nodes it includes information about the configuration parameters.
    It is defined via a begin and an end Node. The rest of the set of Nodes can be determined recursively.
    The configuration is done via a configuration adapter, which is connected to only the Nodes within the MetaNode.
    """

    begin_node: pipeline_node.Node
    """The first Node of the MetaNode"""
    end_node: pipeline_node.Node
    """The last Node of the MetaNode"""
    config_schema: MetaNodeConfigSchema
    """The configuration schema of the MetaNode.
            Corresponds to the according configuration output adapter."""
    config_node: pipeline_node.Node
    """The configuration node, which distributes the configuration variables to the
                underlying nodes."""
    id: str
    """Unique identifier of the MetaNode"""
    pipeline: Optional[pipeline_meta_pipeline.MetaPipeline]
    """Corresponding MetaNode. Is specified when assigning the MetaNode
            to a MetaPipeline. See MetaPipeline"""

    def __init__(
        self,
        id: str,
        begin_node: Optional[pipeline_node.Node] = None,
        end_node: Optional[pipeline_node.Node] = None,
        config_schema: Optional[MetaNodeConfigSchema] = None,
    ):
        """Creates a new MetaNode instance.

        Args:
            begin_node: The first node of the meta node
            end_node: The end node of the meta node
            config_schema: The configuration schema of the meta node.
            name: Optional identifier of the meta node which can be used for display purposes of the UI.
        """
        if begin_node is None:
            @pipeline_task.task_decorator
            def start() -> None:
                return
            self.begin_node = pipeline_node.Node("start", start.get_node_schema(), self)
        else:
            begin_node.meta_node = self
            self.begin_node = begin_node


        if end_node is None:
            @pipeline_task.task_decorator
            def end() -> None:
                return
            self.end_node = pipeline_node.Node("end", end.get_node_schema(), self)
        else:
            begin_node.meta_node = self
            self.begin_node = begin_node
        begin_node.meta_node = self
        end_node.meta_node = self
        self.begin_node = begin_node
        self.end_node = end_node
        self.id = id
        if config_schema is None:
            self.config_schema = MetaNodeConfigSchema({})
            self.config_schema.meta_node = self
        else:
            config_schema_copy = copy.copy(config_schema)
            config_schema_copy.meta_node = self
            self.config_schema = config_schema_copy
        self.config_node = pipeline_node.Node(
            name="config node for " + self.id,
            schema=pipeline_node_schema.ConfigNodeSchema(
                {
                    None: {
                        config_schema.config_params[config_param_key]
                        .variable.identifier: config_schema.config_params[
                            config_param_key
                        ]
                        .variable.var_type
                        for config_param_key in config_schema.config_params
                    }
                }
            ),
            meta_node=self,
        )
