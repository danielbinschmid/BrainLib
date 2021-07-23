from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Dict, List, Any
from collections.abc import Hashable
from ..dsl import DSLFunctionDef, DSLFunction
from .vector_ref import VectorRef


T = TypeVar("T")


class VSABase(ABC, Generic[T]):
    """Abstract base class for VSA and VSAImplementation

    Defines common methods that both VSA and VSAImplementation define.

    Inputs:
        T: The vector type used
    """

    @abstractmethod
    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        """Compiles a DSLFunctionDef

        The provided DSLFunctionDef is transformed into an executable DSLFunction

        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function

        Returns:
            The executable DSLFunction
        """
        pass

    @abstractmethod
    def import_vector(self, vector: T) -> VectorRef:
        """Imports a vector

        Imports a vector and saves it in an internal representation.
        The returned VectorRef is valid until it is deleted using
        delete_vector

        Args:
            vector: The vector to import

        Returns:
            A reference to the imported vector
        """
        pass

    @abstractmethod
    def export_vector(self, vector_ref: VectorRef) -> T:
        """Exports a VectorRef

        Exports the vector associated with ref.
        The exportet vector is independent of the internal
        vector, changes on the internal vector are not represented
        on the exported vector and vice versa. Also note that
        :func:`~brainlib.lowlevel.vsa.VSABase.delete_vector` does
        not affect the exported vector.

        Args:
            vector_ref: The VectorRef to export the underlaying vector
        """
        pass

    @abstractmethod
    def delete_vector(self, vector_ref: VectorRef) -> None:
        """Deletes the vector represented by ref

        Deletes the internal vector associated with ref and
        frees all memory required.

        Args:
            vector_ref: The VectorRef to delete the associated vector

        Note:
            ref is no legal VectorRef afterwards and therefore cannot
            be used any longer
        """
        pass

    @abstractmethod
    def start_profiling(*profilers: List[Hashable]) -> None:
        """Starts profiling

        Starts profiling of specified profilers.
        Profiling continues until :func:`~brainlib.lowlevel.vsa.VSABase.end_profiling`
        has been called

        Args:
            profilers: The id of the profilers to profile
        """
        pass

    @abstractmethod
    def end_profiling() -> Dict[Hashable, Any]:
        """Ends all profiling

        Ends all profiling and returns the collected results

        Returns:
            The results of all profilers that were previously
            started by profiler
        """
        pass
