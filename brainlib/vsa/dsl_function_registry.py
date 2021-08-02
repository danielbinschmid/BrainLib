import numpy
import numpy.typing
from typing import List, Tuple, Callable, Any
from dataclasses import dataclass
from ..dsl import DSLFunctionDef, DSLFunction


@dataclass
class ImplementationStack:
    """A stack of implementations for a DSLFunctionDef with corresponding compatibililty functions.

    TODO: Maybe use priority queue for efficiency.
    """

    """Function to check support."""
    supports_dsl_function_def: Callable[Any, bool]

    """Invokable function for implementation."""
    dsl_function: DSLFunction


class DSLCoreFunctionRegistry:
    """All DSLFunction implementations can be registered globally to provide fallback implementation for unimplemented DSLFunctionDefs.

    Those implementations can be used by any VSAImplementations as fallback, thus they are core functions.
    """

    """Dictionary to associate a name to an ImplementationStack."""
    registered_dsl_functions: dict[str, ImplementationStack]

    def register(
        self,
        dsl_function_def_name: str,
        supports_dsl_function_def: Callable[Any, bool],
        dsl_function: DSLFunction,
    ) -> None:
        """Registers given input parameters in `self`.

        Args:
            dsl_function_def_name: Unique atomic DSLFunction identifier.

            supports_dsl_function_def: Function to check support.

            dsl_function: Invokable function for implementation.
        """

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        """Compiles a DSLFunctionDef

        The provided DSLFunctionDef is transformed into an executable DSLFunction

        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function

        Returns:
            The executable DSLFunction
        """

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if the provided DSLFunctionDef is supported

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """


class DSLFunctionRegistry(DSLCoreFunctionRegistry):
    """All DSLFunction implementations can be registered for the corresponding VSA.

    Passes core function implementations to given DSLCoreFunctionRegistry.
    """

    """The associated core function registry."""
    dsl_core_function_registry: DSLCoreFunctionRegistry

    def __init__(dsl_core_function_registry: DSLCoreFunctionRegistry):
        self.dsl_core_function_registry = dsl_core_function_registry

    def register(
        self,
        dsl_function_def_name: str,
        supports_dsl_function_def: Callable[Any, bool],
        dsl_function: DSLFunction,
    ):
        if self._is_core_function(dsl_function_def_name):
            self.dsl_core_function_registry.register(
                dsl_function_def_name, supports_dsl_function_def, dsl_function
            )
        else:
            self.registered_dsl_functions[dsl_function_def_name] = ImplementationStack(
                supports_dsl_function_def, dsl_function
            )

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        pass

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        pass

    def _is_core_function(self, dsl_function_def_name: str) -> bool:
        """Checks if the DSLFunction is already a core function by name.

        Args:


        Returns:
            True if DSLFunction is registered as a core function.
        """
        if (
            dsl_function_def_name
            in self.dsl_core_function_registry.registered_dsl_functions
        ):
            return True
        return False
