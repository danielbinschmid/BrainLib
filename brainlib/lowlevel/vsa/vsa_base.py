from abc import ABC, abstractmethod
from brainlib.lowlevel.dsl import DSLFunctionDef, DSLFunction


class VSABase(ABC):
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
    def import_vector(self, vector: VectorType) -> VectorRef:
        pass

    @abstractmethod
    def export_vector(self, ref: VectorRef) -> VectorType:
        pass

    @abstractmethod
    def delete_vector(self, ref: VectorRef):
        pass
