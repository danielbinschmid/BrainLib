from __future__ import annotations
from typing import List, Set, Any, Dict, Optional
import brainlib.pipeline.configuration.instance_meta_pipeline_config as pipeline_instance_meta_pipeline_config

import brainlib.pipeline.meta_pipeline as pipeline_meta_pipeline
import brainlib.pipeline.meta_node as pipeline_meta_node
from .key_result_mapping import KeyResultMapping
from .key import Key


class KeyGenerator:
    """
    Generates Key tuples/ list of Keys.

    Provides static methods for Key tuple generation to ensure uniformity of the Key tuples.
    """

    local_key_schema: List[str]
    """The current local keys"""
    config_key_template: List[str]
    """The template for the global configuration keys. Is used to ensure uniformity 
        regarding the order of configuration keys."""

    def __init__(self, pipeline: pipeline_meta_pipeline.MetaPipeline):
        """Creates a new KeyGenerator instance.

        Args:
            pipeline: The associated pipeline.
        """
        self.local_key_schema = []
        self.config_key_template = []
        if not pipeline.config_schema.create_default_instance() is None:
            for (
                default_node_config_instance
            ) in pipeline.config_schema.create_default_instance().node_configs:
                self.config_key_template = self.config_key_template + [
                    config_param_id
                    for config_param_id in default_node_config_instance.values.keys()
                ]
        # TODO: alternative implementation via MetaPipelineConfigSchema
        #  instead of MetaPipelineConfigSchema.create_default_instance(...)

    def to_global_key(
        self,
        config: pipeline_instance_meta_pipeline_config.InstanceMetaPipelineConfig,
        meta_node: pipeline_meta_node.MetaNode,
    ) -> List[Key]:
        """Maps a global pipeline context to a List[Key] instance which fulfills the given self.config_key_template.

        The global key always has following scheme: (x_1, ..., x_c, meta_node) where x_i are the configuration keys.
        The order of the x_i is ensured by self.config_key_template field.

        Args:
            config: The according meta pipeline configuration instance, in which the profiling result is created.
            meta_node: The regarding meta node.

        Returns: The global key as List of Keys.
        """
        return_keys = []
        node_configs_copy: List[Dict[str, Any]] = []
        for instance_meta_node_config in config.node_configs:
            node_configs_copy.append(instance_meta_node_config.values.copy())

        for config_key_id in self.config_key_template:
            for instance_meta_node_config_values in node_configs_copy:
                instance_meta_node_config_values_copy = (
                    instance_meta_node_config_values.copy()
                )
                for config_param_id in instance_meta_node_config_values_copy:
                    # note, that instance_meta_node_config.values is a dict, hence every config_param_id is unique
                    # within one instance_meta_node_config
                    if config_key_id == config_param_id:
                        # that str(instance_meta_node_config_values[config_param_id]) is callable
                        # is checked in InstanceMetaNodeConfig
                        return_keys.append(
                            Key(
                                config_key_id,
                                str(instance_meta_node_config_values[config_param_id]),
                            )
                        )
                        instance_meta_node_config_values.pop(config_param_id)
        return_keys.append(Key("meta_node", meta_node.id))
        return return_keys

    def to_final_key(
        self, global_key: List[Key], local_key: List[Key], metric: str
    ) -> List[Key]:
        """Merges a global key, local key and a metric to a final key.

        Returns: List of Keys which has following template: (x_1, ..., x_c, meta_node, y_1, ..., y_l, metric).
        (x_1, ..., x_c, meta_node) is the global key, (y_1, ..., y_l) the local key and metric the metric.
        """
        # Offensive checks for key input parameter
        assert len(global_key) == len(self.config_key_template) + 1
        for i in range(len(self.config_key_template)):
            assert self.config_key_template[i] == global_key[i].identifier
        assert len(local_key) <= len(self.local_key_schema)
        for i in range(len(local_key)):
            assert local_key[i].identifier == self.local_key_schema[i]

        final_key = global_key + local_key
        final_key.append(Key("metric", metric))

        return final_key

    def to_local_key(self, local_keys: List[Key]) -> List[Key]:
        """Converts new local keys to a List[Key] instance which fits to the current collected local keys.

        The global key always has following scheme: (y_1, ..., y_l) where y_i are the local keys and l the number of
        currently collected different local keys.
        The order of the (y_1, ..., y_l) is ensured by using the self.local_key_schema field.

        Args:
            local_keys: The new local keys.

        Returns: The local key as List of Key instances.

        Raises:
            MultipleKeysForOneKeyIdException: if multiple keys are given for the same key id.
        """
        key_return: List[Key] = []
        # iterate through existing local keys
        for existing_local_key in self.local_key_schema:
            number_of_keys = 0
            for key in local_keys:
                if existing_local_key == key.identifier:
                    if number_of_keys == 0:
                        key_return.append(key)
                        local_keys.remove(key)
                        number_of_keys += 1
                    else:
                        raise MultipleKeysForOneKeyIdException(
                            "Multiple Key instances for same Key id"
                        )
            if number_of_keys == 0:
                # insert None as key value if no proper Key is found in local_keys
                key_return.append(Key(existing_local_key, None))

        # append remaining keys
        for key in local_keys:
            self.local_key_schema.append(key.identifier)
            key_return.append(key)

        return key_return

    def register_local_keys(self, new_local_keys: Set[str]) -> None:
        """Registers a new local key without calling to_local_key.

        Args:
            new_local_keys: Key ids to be registered.
        """
        for new_local_key in new_local_keys:
            if not any(
                new_local_key == registered_key
                for registered_key in self.local_key_schema
            ):
                self.local_key_schema.append(new_local_key)

    def unify_keys(
        self, key_result_mappings: List[KeyResultMapping], prefixes: bool = False
    ) -> List[KeyResultMapping]:
        """Unifies the keys in key_result_mappings, ensures that each key of the KeyResultMappings has the same scheme.

        Ensures, that each key has following uniform scheme:
        (meta_node, x_1, ..., x_c, y_1, ..., y_l, metric)
        where x_1, ..., x_c are all ConfigParams from the MetaPipelineConfigSchema with c as the number of ConfigParams,
        y_1, ..., y_l are all local keys ever used in each collected profiling result with l as the number of
        local keys,
        where metric is the metric of the profiling result
        and meta_node is the identifier of the meta node.
        If a profiling result does not make use of a local key, an empty string is used as key value.
        Local keys which are not registered (in self.pipeline.key_generator.local_key_schema) are ignored. New local
        keys can be registered via self.register_local_keys(new_local_keys: Set[str]).

        Raises:
            MultipleKeysForOneKeyIdException, if multiple keys are given for the same key id.
        Returns: A List of KeyResultMappings, where each List of Keys of each KeyResultMapping has the same template.
        """

        def insert_key_with_key_id(
            key_id: str,
            keys: List[Key],
            converted_keys: Optional[List[Key]] = None,
            exception_message: str = "",
            key_prefix: str = "",
        ) -> List[Key]:
            """Appends Key with Key.identifier key_id to converted_keys."""
            if converted_keys is None:
                converted_keys = []
            if not any(key_id == key.identifier for key in keys):
                converted_keys.append(Key(key_prefix + key_id, None))
            else:
                key_count: int = 0
                for key in keys:
                    if key.identifier == key_id:
                        if key_count == 0:
                            key_count += 1
                            converted_keys.append(Key(key_prefix + key_id, key.value))
                        else:
                            raise MultipleKeysForOneKeyIdException(exception_message)
            return converted_keys

        unified_key_result_mappings = []
        for key_result_mapping in key_result_mappings:
            # first move the meta node key to the beginning. For an empty reference, use None as Key value
            # for multiple reference, raise MULTIPLE_KEYS_FOR_ONE_KEY_ID_EXCEPTION("multiple keys for meta_node key id")

            # then iterate through self.pipeline.key_generator.config_key_template
            # and search for the corresponding key. For an empty reference, use None as Key value

            # then iterate through self.pipeline.key_generator.local_keys
            # and search for the corresponding key. For an empty reference, use None as Key value

            # append metric key to the end. For an empty reference, use None as Key value
            # for multiple reference, raise MULTIPLE_KEYS_FOR_ONE_KEY_ID_EXCEPTION("multiple keys for metric key id")
            if prefixes:
                new_keys = []
                for config_key_id in self.config_key_template:
                    new_keys = insert_key_with_key_id(
                        key_id=config_key_id,
                        keys=key_result_mapping.keys,
                        converted_keys=new_keys,
                        exception_message="multiple keys for "
                        + config_key_id
                        + " key id",
                        key_prefix="c:",
                    )

                new_keys = insert_key_with_key_id(
                    key_id="meta_node",
                    keys=key_result_mapping.keys,
                    converted_keys=new_keys,
                    exception_message="multiple keys for meta_node key id",
                )

                for local_key_id in self.local_key_schema:
                    new_keys = insert_key_with_key_id(
                        key_id=local_key_id,
                        keys=key_result_mapping.keys,
                        converted_keys=new_keys,
                        exception_message="multiple keys for "
                        + local_key_id
                        + " key id",
                        key_prefix="l:",
                    )

                new_keys = insert_key_with_key_id(
                    key_id="metric",
                    keys=key_result_mapping.keys,
                    converted_keys=new_keys,
                    exception_message="multiple keys for metric key id",
                )
            else:
                new_keys = []
                for config_key_id in self.config_key_template:
                    new_keys = insert_key_with_key_id(
                        key_id=config_key_id,
                        keys=key_result_mapping.keys,
                        converted_keys=new_keys,
                        exception_message="multiple keys for "
                        + config_key_id
                        + " key id",
                    )

                new_keys = insert_key_with_key_id(
                    key_id="meta_node",
                    keys=key_result_mapping.keys,
                    converted_keys=new_keys,
                    exception_message="multiple keys for meta_node key id",
                )
                for local_key_id in self.local_key_schema:
                    new_keys = insert_key_with_key_id(
                        key_id=local_key_id,
                        keys=key_result_mapping.keys,
                        converted_keys=new_keys,
                        exception_message="multiple keys for "
                        + local_key_id
                        + " key id",
                    )

                new_keys = insert_key_with_key_id(
                    key_id="metric",
                    keys=key_result_mapping.keys,
                    converted_keys=new_keys,
                    exception_message="multiple keys for metric key id",
                )

            unified_key_result_mappings.append(
                KeyResultMapping(new_keys, key_result_mapping.result)
            )
        return unified_key_result_mappings


class MultipleKeysForOneKeyIdException(Exception):
    """Exception if more than one key is given for the same key id."""
