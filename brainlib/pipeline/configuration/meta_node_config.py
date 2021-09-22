from __future__ import annotations
from typing import List
import brainlib.pipeline.meta_node as pipeline_meta_node
from .config_param_values import ConfigParamValues
import brainlib.pipeline.configuration.instance_meta_node_config as instance_meta_node_config
from .meta_node_config_schema import MetaNodeConfigSchema


class MetaNodeConfig:
    """
    Contains information about a single extended configuration of a meta node.

    When for a meta node, which contains a configuration schema, multiple values for one configuration parameter
    are meant to be tested, a MetaNodeConfig can be instantiated. It contains a list of values for each configuration
    parameter of the associated meta node.
    """

    meta_node: pipeline_meta_node.MetaNode
    """The associated meta node."""
    extended_params: List[ConfigParamValues]
    """The sets of values for corresponding configuration parameter. Each ConfigParamValues has to contain the 
            identifier of an existing ConfigParam in the associated meta node."""

    def __init__(
        self,
        meta_node: pipeline_meta_node.MetaNode,
        extended_params: List[ConfigParamValues],
    ):
        """Creates a new MetaNodeConfig instance.

        Args:
            meta_node: The associated meta node.
            extended_params: The set of values for each extended configuration parameter.
        """
        self.meta_node = meta_node
        for config_param_values in extended_params:
            if (
                config_param_values.identifier
                not in meta_node.config_schema.config_params
            ):
                raise ValueError(
                    "Fail to associate ConfigParamValues identifier of extended_params to config_params in"
                    "meta node schema."
                )
        self.extended_params = extended_params

    @property
    def schema(self) -> MetaNodeConfigSchema:
        """(MetaNodeConfigSchema): Returns the config_schema of the associated meta node."""
        return self.meta_node.config_schema

    def create_instances(
        self,
    ) -> List[instance_meta_node_config.InstanceMetaNodeConfig]:
        """Creates unambiguous configuration tuples with which the associated meta node can be executed.

        It is required, that for each ConfigParam a ConfigParamValues is specified in self.extended_params (The order
        does not matter).

        Returns:
            list of InstanceMetaNodeConfig, thus a list of configuration compositions for which a meta node can be
                executed.

        Raises:
            UnsuitableExtendedParamsException: if the extended_params does not fit with the config_params of the
                config schema."""
        # TODO: type checking
        # test if extended params is correct
        if len(self.extended_params) != len(self.meta_node.config_schema.config_params):
            raise UnsuitableExtendedParamsException(
                "Field self.extended_params has not same number of elements as the required"
                "number of config_params"
            )
        extended_param_lookup = {}

        for extended_param in self.extended_params:
            for config_param_id in self.meta_node.config_schema.config_params:
                if (
                    extended_param.identifier
                    == self.meta_node.config_schema.config_params[
                        config_param_id
                    ].identifier
                ):
                    extended_param_lookup[
                        self.meta_node.config_schema.config_params[config_param_id]
                    ] = extended_param
        if len(extended_param_lookup) != len(self.extended_params):
            raise UnsuitableExtendedParamsException(
                "The requirement, that each extended_param corresponds to exactly one config param "
                "does not hold for every extended param in self.extended_params."
            )

        values_dict_for_each_instance = [{}]
        for config_param in extended_param_lookup:
            new_values_dict_for_each_instance = []
            for values_dict in values_dict_for_each_instance:
                for value in extended_param_lookup[config_param].values:
                    new_values_dict = values_dict.copy()
                    new_values_dict[config_param.identifier] = value
                    new_values_dict_for_each_instance.append(new_values_dict)
            values_dict_for_each_instance = new_values_dict_for_each_instance.copy()
        instances = []
        for values_dict in values_dict_for_each_instance:
            instances.append(
                instance_meta_node_config.InstanceMetaNodeConfig(
                    self.meta_node, values_dict
                )
            )
        return instances


class UnsuitableExtendedParamsException(Exception):
    """If the extended_params does not fit with the config_params of the config schema."""
