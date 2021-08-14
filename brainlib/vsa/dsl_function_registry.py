import numpy
import numpy.typing
from typing import List, Tuple, Callable, Any, Optional, Hashable, Type
from enum import Enum, auto
from dataclasses import dataclass
from .vsa_plugin_registry import NoSupportedImplementationError
from ..dsl import DSLFunctionDef, DSLFunction


class ImplementationFlag(Enum):
    """Defines implementation priority selection during compilation.
    TODO: Maybe add `PERFORMANCE` for priority queue efficiency.
    """

    COMPATIBILITY = auto()
    """Find any suitable implementation."""

    OPTIMIZE_FOR = auto()
    """Prefer specific implementation before other implementations."""

    FORCE = auto()
    """Force the use of a specific implementation."""


@dataclass
class ImplementationElement:
    """An element in an ImplementationStack."""

    supports_dsl_function_def: Callable[DSLFunctionDef, bool]
    """Function to check support."""

    dsl_function: DSLFunction
    """Invokable function for implementation."""


class DSLCoreFunctionRegistry:
    """Core DSLFunction implementations can be registered globally to provide fallback implementation for unimplemented DSLFunctionDefs.

    Those implementations can be used by any VSAImplementations as fallback, thus they are core functions.
    """

    """Dictionary to associate a name to an ImplementationStack."""
    registered_dsl_functions: dict[DSLFunctionDef, List[ImplementationElement]]

    def __init__(self):
        self.registered_dsl_functions = dict()

    def register(
        self,
        dsl_function_def_type: Type[DSLFunctionDef],
        supports_dsl_function_def: Callable[[DSLFunctionDef], bool],
        compilation_function: Callable[
            [DSLFunctionDef, List[DSLFunction]], DSLFunction
        ],
    ) -> None:
        """Registers given input parameters in `self`.

        Args:
            dsl_function_def_type: Unique atomic DSLFunction identifier.

            supports_dsl_function_def: Function to check support.

            compilation_function: Invocable compilation function of implementation.
        """
        self.registered_dsl_functions[dsl_function_def_type] = [
            ImplementationElement(supports_dsl_function_def, compilation_function)
        ]

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        """Compiles a DSLFunctionDef

        The provided DSLFunctionDef is transformed into an executable DSLFunction.

        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function.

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
        composition = dsl_function_def.composition_to_list()
        if not all(
            [
                type(atomic_dsl_function_def) in self.registered_dsl_functions
                for atomic_dsl_function_def in composition
            ]
        ):
            return False
        for atomic_dsl_function_def in composition:
            if not any(
                [
                    # TODO: Specify input of supports_dsl_function_def.
                    implementation.supports_dsl_function_def(dsl_function_def)
                    for implementation in self.registered_dsl_functions[
                        type(atomic_dsl_function_def)
                    ]
                ]
            ):
                return False
        return True


class DSLFunctionRegistry(DSLCoreFunctionRegistry):
    """All DSLFunction implementations can be registered for the corresponding VSA.

    Passes core function implementations to given DSLCoreFunctionRegistry.
    """

    dsl_core_function_registry: DSLCoreFunctionRegistry
    """The associated core function registry."""

    def __init__(self, dsl_core_function_registry: DSLCoreFunctionRegistry):
        super().__init__()
        self.dsl_core_function_registry = dsl_core_function_registry

    def register(
        self,
        dsl_function_def_type: Type[DSLFunctionDef],
        supports_dsl_function_def: Callable[[DSLFunctionDef], bool],
        compilation_function: Callable[[DSLFunctionDef], DSLFunction],
    ):
        if self._is_core_function(dsl_function_def_type):
            self.dsl_core_function_registry.register(
                dsl_function_def_type, supports_dsl_function_def, compilation_function
            )
        else:
            self.registered_dsl_functions[dsl_function_def_type] = [
                ImplementationElement(supports_dsl_function_def, compilation_function)
            ]

    def compile(
        self,
        dsl_function_def: DSLFunctionDef,
        implementation_flag: Optional[ImplementationFlag] = ImplementationFlag(1),
    ) -> DSLFunction:
        """
        Args:
            implementation_flag: Assigned compilation flag that is used in combination with VSAConfig to determine implementation prioritisation.
        """
        if implementation_flag is ImplementationFlag(1):
            if self.hierarchy_supports_function(dsl_function_def):
                dsl_function_def_slices = list()
                while dsl_function_def.input_argument is not None:
                    if type(dsl_function_def) in self.registered_dsl_functions:
                        dsl_function_def = dsl_function_def.input_argument
                    else:
                        dsl_function_def
            else:
                raise NoSupportedImplementationError()
        else:
            raise NotImplementedError()

    def hierarchy_supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        return self.dsl_core_function_registry.supports_function(
            dsl_function_def
        ) or super().supports_function(dsl_function_def)

    def _is_core_function(self, dsl_function_def_name: str) -> bool:
        """Checks if the DSLFunction is already a core function by name.

        Args:
            dsl_function_def_name: Unique atomic DSLFunction identifier.

        Returns:
            True if DSLFunction is registered as a core function.
        """
        if (
            dsl_function_def_name
            in self.dsl_core_function_registry.registered_dsl_functions
        ):
            return True
        return False
