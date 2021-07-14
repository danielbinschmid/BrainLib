from typing import TypeVar, Generic
from .vsa_base import VSABase

T = TypeVar("T")


class VSAImplementation(VSABase[T]):
    """
    """
    
    def __init__(self, config=None):
        self.config = config
