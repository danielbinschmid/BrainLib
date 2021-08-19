from __future__ import annotations
from typing import List, Tuple, Callable, Any, Optional, Type
from dataclasses import dataclass
import brainlib.vsa.vsa as vsa_core
from ..dsl import DSLFunctionDef, DSLCoreFunctionDef, DSLFunction, VoidType


@dataclass
class ImplementationElement:
    """An element in an ImplementationStack."""

    supports_dsl_function_def: Callable[DSLFunctionDef, bool]
    """Function to check support."""

    compile: Callable[[Any, ...], DSLFunction]
    """Invokable function for implementation."""

    def __eq__(self, other: ImplementationElement):
        if isinstance(other, ImplementationElement):
            return self.compile == other.compile
        else:
            return False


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

    def compile(
        dsl_function: DSLFunction,
        dsl_function_def: DSLFunctionDef,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        """Compiles a DSLFunctionDef

        Args:
            dsl_function: Given DSLFunction to compose the compiled function with.

            dsl_function_def: The DSLFunctionDef to compile.

            inner_dsl_functions: Tuple of lambdas given for inner DSLFunction impementation usage.

        Returns:
            The executable DSLFunction.
        """
        # TODO: Add access to own registry to overload.
        if not isinstance(dsl_function_def, DSLCoreFunctionDef):
            NotACoreFunctionDefError()
        return dsl_function_def.compile(
            dsl_function, dsl_function_def, inner_dsl_functions
        )

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if the provided DSLFunctionDef is supported

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """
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
                or isinstance(atomic_dsl_function_def, DSLCoreFunctionDef)
                for atomic_dsl_function_def in composition
            ]
        ):
            return False
        for atomic_dsl_function_def in composition:
            if not isinstance(atomic_dsl_function_def, DSLCoreFunctionDef):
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


class NotACoreFunctionDefError(ValueError):
    """The given DSLFunctionDef is not a DSLCoreFunctionDef."""


class DSLFunctionRegistry:
    """All DSLFunction implementations can be registered for the corresponding VSA.

    Passes core function implementations to given DSLCoreFunctionRegistry.
    """

    vsa: vsa_core.VSA
    """The to this registry associated VSA."""

    dsl_core_function_registry: DSLCoreFunctionRegistry
    """The associated core function registry."""

    def __init__(
        self,
        dsl_core_function_registry: Optional[DSLCoreFunctionRegistry] = None,
        vsa: Optional[vsa_core.VSA] = None,
    ):
        self.vsa = vsa
        if dsl_core_function_registry is None:
            dsl_core_function_registry = DSLCoreFunctionRegistry()
        self.dsl_core_function_registry = dsl_core_function_registry

    @property
    def registered_dsl_functions(
        self,
    ) -> dict[DSLFunctionDef, List[ImplementationElement]]:
        """Dynamically builds dictionary from given VSA and its implementations."""
        if self.vsa is None:
            raise AttributeError(
                "VSA needs to be set as class attribute to resolve existing supported atomic DSLFunctionDef types."
            )
        registered_dsl_functions = dict()
        for implementation in self.vsa.implementations:
            for (
                supported_atomic_dsl_function_def_type
            ) in implementation.supported_atomic_dsl_function_def_types:
                if supported_atomic_dsl_function_def_type in registered_dsl_functions:
                    registered_dsl_functions[
                        supported_atomic_dsl_function_def_type
                    ].append(
                        ImplementationElement(lambda x: True, implementation.compile)
                    )
                else:
                    registered_dsl_functions[supported_atomic_dsl_function_def_type] = [
                        ImplementationElement(lambda x: True, implementation.compile)
                    ]
        return registered_dsl_functions

    def compile(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> DSLFunction:
        """
        Args:
            implementation_flag: Assigned compilation flag that is used in combination with VSAConfig to determine implementation prioritisation.

            Behaviour:
                Iterates over DSLFunctionDef and cuts into supported sections of different implementations.
                Non supported core functions are compiled recursively by precompiling inner functions
                and distributing the DSLCoreFunctionDef compilation to DSLCoreFunctionRegistry.
        """
        dsl_function = lambda x: x
        current_implementation_element = None
        outer_dsl_function_def = dsl_function_def
        depth = 0
        while True:
            if type(dsl_function_def) in self.registered_dsl_functions:
                current_implementation_element = self.registered_dsl_functions[
                    type(dsl_function_def)
                ][0]
                if dsl_function_def.input_argument is None:
                    outer_dsl_function = current_implementation_element.compile(
                        outer_dsl_function_def
                    )
                    dsl_function_tmp = dsl_function
                    dsl_function = lambda x: dsl_function_tmp(outer_dsl_function(x))
                    break
                if (
                    current_implementation_element
                    not in self.registered_dsl_functions[type(dsl_function_def)]
                ):
                    (
                        cut_outer_dsl_function_def,
                        dsl_function_def,
                    ) = self._cut_dsl_function_def(outer_dsl_function_def, depth)
                    depth = 0
                    outer_dsl_function = current_implementation_element.compile(
                        cut_outer_dsl_function_def
                    )
                    outer_dsl_function_def = dsl_function_def
                    dsl_function_tmp = dsl_function
                    dsl_function = lambda x: dsl_function_tmp(outer_dsl_function(x))
                    continue
            else:
                inner_dsl_functions = self._compile_inner_function_defs(
                    dsl_function_def
                )
                (
                    cut_outer_dsl_function_def,
                    dsl_function_def,
                ) = self._cut_dsl_function_def(outer_dsl_function_def, depth)
                depth = 0
                if cut_outer_dsl_function_def is not None:
                    outer_dsl_function = current_implementation_element.compile(
                        cut_outer_dsl_function_def
                    )
                    dsl_function = lambda x: dsl_function_tmp(outer_dsl_function(x))
                outer_dsl_function = self.dsl_core_function_registry.compile(
                    dsl_function_def, inner_dsl_functions
                )
                dsl_function_tmp = dsl_function
                dsl_function = lambda x: dsl_function_tmp(outer_dsl_function(x))
            if dsl_function_def.input_argument is not None:
                dsl_function_def = dsl_function_def.input_argument
                depth += 1
            else:
                break
        return dsl_function

    def dsl_function_def_partition_to_supported(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> List[Tuple[DSLFunctionDef, ImplementationElement]]:
        """Partitions a given DSLFunctionDef to supported chunks with their corresponding implementation."""
        composition = dsl_function_def.composition_to_list()
        dsl_function_def_partition = list()
        for atomic_dsl_function_def in composition:
            if type(dsl_function_def) in self.registered_dsl_functions:
                implementation_element = self.registered_dsl_functions[
                    type(dsl_function_def)
                ]
            else:
                implementation_element = None
            dsl_function_def_partition.append(
                (atomic_dsl_function_def, implementation_element)
            )

    def reduce_dsl_function_def_partition(
        self,
        dsl_function_def_partition: List[Tuple[DSLFunction, ImplementationElement]],
    ):
        """Composed DSLFunctionDef with similar implementations.

        Behaviour:
            An additional element is added to `dsl_function_def_partition`
            to be able to complete the reduced list.
        """
        reduced_dsl_function_def_partition = list()
        reduced_dsl_function_def_partition_elements = list()
        current_implementation_element = dsl_function_def_partition[0][1]
        dsl_function_def_partition.append(
            (
                DSLFunctionDef([(VoidType(), VoidType())]),
                ImplementationElement(lambda x: True, lambda x: x),
            )
        )
        for dsl_function_def_partition_element in dsl_function_def_partition[1:]:
            if dsl_function_def_partition_element[1] == current_implementation_element:
                print(1)
                reduced_dsl_function_def_partition_elements.append(
                    dsl_function_def_partition_element
                )
            else:
                print(1)
                reduced_dsl_function_def_partition_elements_composition = [
                    reduced_dsl_function_def_partition_element[0]
                    for reduced_dsl_function_def_partition_element in reduced_dsl_function_def_partition_elements
                ]
                dsl_function_def = DSLFunctionDef.from_composition(
                    reduced_dsl_function_def_partition_elements_composition
                )
                dsl_function_def_partition.append(dsl_function_def)
                reduced_dsl_function_def_partition_elements_composition = []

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

    def hierarchy_supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if a DSL function registry is supported either in `self` or `self.dsl_core_function_registry`."""
        return self.dsl_core_function_registry.supports_function(
            dsl_function_def
        ) or self.dsl_core_function_registry.supports_function(dsl_function_def)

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

    def _cut_dsl_function_def(
        self,
        dsl_function_def: DSLFunctionDef,
        depth: int,
    ) -> Tuple[DSLFunctionDef, DSLFunctionDef]:
        """Cuts DSLFunctionDef at input argument.

        Args:
            dsl_function_def: The DSLFunctionDef to cut.

        Returns:
            A tuple of both DSLFunctionDef pieces
        """
        composition = dsl_function_def.composition_to_list()
        outer_composition = composition[:depth]
        inner_composition = composition[depth:]
        dsl_function_def.input_argument = None
        outer_dsl_function_def = DSLFunctionDef.from_composition(outer_composition)
        inner_dsl_function_def = DSLFunctionDef.from_composition(inner_composition)
        return (outer_dsl_function_def, inner_dsl_function_def)

    def _compile_inner_function_defs(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> Tuple[DSLFunctionDef, DSLFunctionDef]:
        """Compiles each inner DSLFunctionDef of a DSLFunctionDef recursively.

        Args:
            dsl_function_def: The DSLFunctionDef to apply this operation on.

        Returns:
            A list of multiple recusively compiled DSLFunction.
        """
        if dsl_function_def.inner_dsl_function_defs is None:
            return None
        inner_dsl_functions = []
        for inner_dsl_function_def in dsl_function_def.inner_dsl_function_defs:
            inner_dsl_function = self.compile(inner_dsl_function_def)
            inner_dsl_functions.append(inner_dsl_function)
        return inner_dsl_functions
