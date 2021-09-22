from __future__ import annotations
from abc import abstractmethod, ABC
import brainlib.pipeline.configuration.meta_pipeline_config_set as meta_pipeline_config_set


class MetaPipelineConfigSetLike(ABC):
    """Interface for classes which can be converted into a MetaPipelineConfigSet"""

    @abstractmethod
    def to_meta_pipeline_config_set(
        self,
    ) -> meta_pipeline_config_set.MetaPipelineConfigSet:
        """Converts this instance into a MetaPipelineConfigSet

        Returns:
            The created MetaPipelineConfigSet
        """
