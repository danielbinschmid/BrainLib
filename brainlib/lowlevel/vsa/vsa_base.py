from abc import ABC, abstractmethod
from typing import Generic, TypeVar
from ..dsl import DSLFunctionDef, DSLFunction
from .vector_ref import VectorRef


T = TypeVar("T")

class VSABase(ABC, Generic[T]):
    """Abstract base class for VSA and VSAImplementation

    Defines common methods that both VSA and VSAImplementation define.
    """

    @abstractmethod
    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        """Compiles a DSLFunctionDef

        The provided DSLFunctionDef is transformed into an executableDSLFunction

        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function

        Returns:
            The executable DSLFunction
        """
        pass

    @abstractmethod
    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if a DSLFunctionDef is supported

        Checks if the provided DSLFunctionDef is supported or can be mocked

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """
        pass

    @abstractmethod
    def import_vector(self, vector: T) -> VectorRef:
        pass

    @abstractmethod
    def export_vector(self, ref: VectorRef) -> T:
        pass

    @abstractmethod
    def delete_vector(self, ref: VectorRef):
        pass
