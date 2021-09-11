import numpy.typing
from typing import (
    Tuple,
    TypeVar,
    Generic,
)
from abc import ABC
from brainlib.vsa.vsa_python_implementation import VSAPythonImplementation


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
