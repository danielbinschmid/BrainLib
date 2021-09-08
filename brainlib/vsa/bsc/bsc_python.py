import numpy.typing
from typing import (
    List,
    Tuple,
    Optional,
    Dict,
    Any,
    Callable,
    Type,
    TypeVar,
    Generic,
)
from collections.abc import Hashable
from abc import abstractmethod, ABC
from brainlib.vsa.vsa_python_implementation import VSAPythonImplementation
from brainlib.vsa.vector_ref import InternalVectorRef
from brainlib.dsl import *
from brainlib.dsl.dsl_function import DoubleBranchingError


TVectorImplementation = TypeVar("TVectorImplementation")
TUnnormalizedVectorImplementation = TypeVar("TUnnormalizedVectorImplementation")


class BSCPython(
    VSAPythonImplementation[
        numpy.typing.NDArray[bool],
        Tuple[numpy.typing.NDArray[numpy.intc], int],
        TVectorImplementation,
        TUnnormalizedVectorImplementation,
    ],
    ABC,
    Generic[TVectorImplementation, TUnnormalizedVectorImplementation],
):
    """BSC implementation using Python and Numpy features."""
