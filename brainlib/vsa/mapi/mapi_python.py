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


class MAPIPython(
    VSAPythonImplementation[
        numpy.typing.NDArray[numpy.intc],
        numpy.typing.NDArray[numpy.intc],
        TVectorImplementation,
        TUnnormalizedVectorImplementation,
    ],
    ABC,
    Generic[TVectorImplementation, TUnnormalizedVectorImplementation],
):
    """MAPI implementation using Python and Numpy features."""

    def delete_vector(self, ref: InternalVectorRef) -> None:
        raise NotImplementedError()

    def start_profiling(self, *profilers: List[Hashable]) -> None:
        raise NotImplementedError()

    def end_profiling(self) -> Dict[Hashable, Any]:
        raise NotImplementedError()
