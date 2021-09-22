import numpy
import numpy.typing
from typing import List
from .vsa import VSA
from .vsa_implementation import VSAImplementation
from .mapi_python import MAPIConfig
from ..dsl.dsl_types import *


class MAPI(VSA[numpy.typing.NDArray[numpy.intc], numpy.typing.NDArray[numpy.intc]]):
    """VSA using Multiply add permutate with intergers

    Bind is defined using elementwise multiplication.
    Bundle is defined by elementwise addition.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, implementations: List[VSAImplementation]):
        super().__init__(implementations, MAPIConfig())
