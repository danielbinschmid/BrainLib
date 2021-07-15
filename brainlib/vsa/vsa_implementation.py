from typing import TypeVar, Generic, Optional
from collections.abc import Hashable
from abc import ABC, abstractmethod
from .vsa_base import VSABase
from .vsa_config import VSAConfig


T = TypeVar("T")


class VSAImplementation(VSABase[T]):
    """Implementaiton of a VSA

    Defines the low-level behaviour of a VSA.
    The type of vector used by this VSAImplementation
    is defined by the generic type ``T``.
    This class should always be used in combination with a VSA

    Inputs:
        T: The vector type used
    """

    config: VSAConfig
    supports_int: bool = False
    supports_float: bool = False
    supports_bool: bool = False
    supported_profilers: list[Hashable]

    def __init__(self, config: VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        self.config = config
        self.supported_profilers = []


class VSAImplementationDef:
    implementation_id: Hashable

    @abstractmethod
    def is_hardware_supported(self) -> bool:
        pass

    @abstractmethod
    def supports_config(self, vsa_config: VSAConfig) -> bool:
        pass

    @abstractmethod
    def calc_efficiency(self, vsa_config: VSAConfig) -> float:
        pass

    @abstractmethod
    def create_implementation(self, vsa_config: VSAConfig) -> VSAImplementation:
        pass
