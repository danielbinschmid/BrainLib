from __future__ import annotations
from typing import List
import brainlib.pipeline.configuration.instance_meta_pipeline_config as pipeline_instance_meta_pipeline_config
import brainlib.pipeline.meta_node as pipeline_meta_node
from .result_entry import ResultEntry
from .key_result_mapping import KeyResultMapping


class KeyGenerator:
    """
    Generates Key tuples/ list of Keys.

    Provides static methods for Key tuple generation to ensure uniformity of the Key tuples.
    """

    config_keys: List[ResultEntry]
    """Configuration keys"""

    def __init__(
        self, config: pipeline_instance_meta_pipeline_config.InstanceMetaPipelineConfig
    ):
        """Creates a new KeyGenerator instance.

        Uses a InstanceMetaPipelineConfig to creates keys for

        Args:
            config: The config which should be transformed to a global key schema
        """

        self.config_keys = []
        for meta_node_config in config.node_configs:
            for identifier, value in meta_node_config.values.items():
                self.config_keys.append(
                    ResultEntry(
                        f"{meta_node_config.meta_node.id}.{identifier}",
                        "c",
                        value,
                        meta_node_config.meta_node.config_schema.config_params[
                            identifier
                        ].var_type,
                    )
                )

    def to_global_mapping(
        self,
        key_result_mapping: KeyResultMapping,
        meta_node: pipeline_meta_node.MetaNode,
    ) -> KeyResultMapping:
        """Maps local KeyResultMapping to a global KeyResultMapping

        Order guarantees that config keys come first, followed by the MetaNode, last come local keys

        Args:
            key_result_mapping: KeyResultMapping to transform
            meta_node: The regarding meta node

        Returns:
            The global KeyResultMapping including config keys and MetaNode key
        """

        return KeyResultMapping(
            [
                *self.config_keys,
                ResultEntry("meta_node", None, meta_node.id, str),
                *key_result_mapping.keys,
            ],
            key_result_mapping.result,
        )
