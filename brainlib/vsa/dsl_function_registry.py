from __future__ import annotations
from typing import List, Tuple, Callable, Any, Optional, Type, Dict, Union
from collections import defaultdict
from dataclasses import dataclass
import brainlib.vsa.vsa as vsa_core
from ..dsl import DSLFunctionDef, DSLCoreFunctionDef, DSLFunction, VoidType


@dataclass
class _ImplementationElement:
    """An element in an ImplementationStack."""

    supports_dsl_function_def: Callable[[DSLFunctionDef], bool]
    """Function to check support."""

    compile: Callable[..., DSLFunction]
    """Invokable function for implementation."""

    def __eq__(self, other: Any):
        if isinstance(other, _ImplementationElement):
            return self.compile == other.compile
        else:
            return False


class _MissingImplementationElement:
    """Represents a missing implementation. Pairwise difference in comparison to simple None."""


_ImplementationElementOptional = Union[
    _ImplementationElement, _MissingImplementationElement
]


class DSLCoreFunctionRegistry:
    """Core DSLFunction implementations can be registered globally to provide fallback implementation for unimplemented DSLFunctionDefs.

    Those implementations can be used by any VSAImplementations as fallback, thus they are core functions.
    """

    registered_dsl_functions: Dict[Type[DSLFunctionDef], List[_ImplementationElement]]
    """Dictionary to associate a name to an ImplementationStack."""

    def __init__(self):
        self.registered_dsl_functions = defaultdict(list)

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
        self.registered_dsl_functions[dsl_function_def_type].insert(
            0, _ImplementationElement(supports_dsl_function_def, compilation_function)
        )

    def compile(
        self,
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
        if not isinstance(dsl_function_def, DSLCoreFunctionDef):
            NotACoreFunctionDefError()
        if type(dsl_function_def) in self.registered_dsl_functions:
            implementation_elements = self.registered_dsl_functions[
                type(dsl_function_def)
            ]
            current_implementation_element = next(
                (
                    implementation_element
                    for implementation_element in implementation_elements
                    if implementation_element.supports_dsl_function_def(
                        dsl_function_def
                    )
                ),
                None,
            )
            if current_implementation_element is not None:
                return current_implementation_element.compile(
                    dsl_function, inner_dsl_functions
                )
        assert isinstance(dsl_function_def, DSLCoreFunctionDef)
        return dsl_function_def.compile(dsl_function, inner_dsl_functions)

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if the provided DSLFunctionDef is supported and atomic.

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support

        Returns:
            True if dsl_function_def is supported, otherwise False
        """

        if (
            isinstance(dsl_function_def, DSLCoreFunctionDef)
            and dsl_function_def.input_argument is None
        ):
            return True
        if (
            type(dsl_function_def) in self.registered_dsl_functions
            and dsl_function_def.input_argument is None
        ):
            return True
        return False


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
        vsa: vsa_core.VSA,
        dsl_core_function_registry: Optional[DSLCoreFunctionRegistry] = None,
    ):
        self.vsa = vsa
        if dsl_core_function_registry is None:
            dsl_core_function_registry = DSLCoreFunctionRegistry()
        self.dsl_core_function_registry = dsl_core_function_registry

    def _query_for_atomic_dsl_function_def_support(
        self, dsl_function_def: DSLFunctionDef
    ) -> Callable[..., Any]:
        """Queries for an implementation that supports the given atomic DSLFunctionDef.

        Args:
            dsl_function_def: An atomic DSLFunctionDef.

        Returns:
            Supporting _ImplementationElement."""
        for implementation in self.vsa.implementations:
            if implementation.supports_atomic_dsl_function_def(dsl_function_def):
                return _ImplementationElement(lambda x: True, implementation.compile)
        return _MissingImplementationElement()

    def _query_for_dsl_function_def_support(
        self, dsl_function_def: DSLFunctionDef
    ) -> Callable[..., Any]:
        """Queries for an implementation that supports the given non-atomic DSLFunctionDef.

        Args:
            dsl_function_def: A non-atomic DSLFunctionDef.

        Returns:
            Supporting _ImplementationElement."""
        current_implementation_element = (
            self._query_for_atomic_dsl_function_def_support(dsl_function_def)
        )
        if all(
            current_implementation_element
            == self._query_for_atomic_dsl_function_def_support(inner_dsl_function_def)
            for inner_dsl_function_def in dsl_function_def.composition_with_inner_dsl_function_defs_to_list()
        ):
            return current_implementation_element
        return _MissingImplementationElement()

    def _supports_atomic_dsl_function_def(
        self, dsl_function_def: DSLFunctionDef
    ) -> bool:
        """Checks if supporting implementation is existent for given atomic DSLFunctionDef.

        Args:
            dsl_function_def: An atomic DSLFunctionDef.

        Returns:
            True, if supported.
        """
        for implementation in self.vsa.implementations:
            if implementation.supports_atomic_dsl_function_def(dsl_function_def):
                return True
        return False

    def _supports_dsl_function_def(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks support for non-atomic DSLFunctionDef.

        Args:
            dsl_function_def: A non-atomic DSLFunctionDef

        Returns:
            True, if supported.
        """
        current_implementation_element = (
            self._query_for_atomic_dsl_function_def_support(dsl_function_def)
        )
        return all(
            current_implementation_element
            == self._query_for_atomic_dsl_function_def_support(inner_dsl_function_def)
            for inner_dsl_function_def in dsl_function_def.composition_with_inner_dsl_function_defs_to_list()
        )

    def compile(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> DSLFunction:
        """Compiles the given DSLFunctionDef by cutting it to supported sections.
        Optimizes for the minimum possible amount of cuts.

        Args:
            dsl_function_def: The DSLFunctionDef to compile.

        Returns:
            The executable DSLFunction.

        Behaviour:
            Iterates over DSLFunctionDef and cuts into supported sections of different implementations.
            Non supported core functions are compiled recursively by precompiling inner functions
            and distributing the DSLCoreFunctionDef compilation to DSLCoreFunctionRegistry.
        """
        dsl_function = lambda x: x
        dsl_function_def_partition = self.dsl_function_def_partition_to_supported(
            dsl_function_def
        )
        reduced_dsl_function_def_partition = self.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )

        for (
            reduced_dsl_function_def_partition_element
        ) in reduced_dsl_function_def_partition:
            (
                dsl_function_def,
                implementation_element,
            ) = reduced_dsl_function_def_partition_element
            if implementation_element is not None:
                if not isinstance(
                    implementation_element, _MissingImplementationElement
                ):
                    inner_dsl_function = implementation_element.compile(
                        dsl_function_def
                    )
                    dsl_function = self._compose_function(
                        dsl_function, inner_dsl_function
                    )
                else:
                    inner_dsl_functions = self._compile_inner_function_defs(
                        dsl_function_def
                    )
                    dsl_function = self.dsl_core_function_registry.compile(
                        dsl_function, dsl_function_def, inner_dsl_functions
                    )
            else:
                raise MissingImplementationIsNoneTypeError()

        def dsl_function_tmp(input_argument: Optional[Any] = None) -> Any:
            """Wraps DSLFunction with Optional input."""
            return dsl_function(input_argument)

        return dsl_function_tmp

    def _compose_function(
        self, dsl_function: DSLFunction, inner_dsl_function: DSLFunction
    ) -> DSLFunction:
        """Wrapper function for DSLFunction compositions
        to prevent variable name redefinition recursion conflics.

        Args:
            dsl_function: The outer DSLFunction to compose.
            inner_dsl_function: The inner DSLFunction to compose.

        Returns:
            The composed DSLFunction.
        """
        return lambda x: dsl_function(inner_dsl_function(x))

    def dsl_function_def_partition_to_supported(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> List[Tuple[DSLFunctionDef, _ImplementationElementOptional]]:
        """Partitions a given DSLFunctionDef to supported chunks with their corresponding implementation.

        Args:
            dsl_function_def: The DSLFunctionDef to partition.

        Returns:
            A correct partition which assigns an ImplementationElementOptional to each atomic DSLFunctionDef.
        """
        composition = dsl_function_def.composition_to_list()
        dsl_function_def_partition = []
        implementation_element: _ImplementationElementOptional
        for dsl_function_def in composition:
            implementation_element = self._query_for_dsl_function_def_support(
                dsl_function_def
            )
            dsl_function_def_partition.append(
                (dsl_function_def, implementation_element)
            )
        return dsl_function_def_partition

    def reduce_dsl_function_def_partition(
        self,
        dsl_function_def_partition: List[
            Tuple[DSLFunctionDef, _ImplementationElementOptional]
        ],
    ):
        """Composed DSLFunctionDef with similar implementations.

        Behaviour:
            An additional element is added to `dsl_function_def_partition`
            to be able to complete the reduced list.

        Args:
            dsl_function_def_partition: Partitions containing atomic DSLFunctionDef
                with a corresponding ImplementationElementOptional.

        Returns:
            A reduced partition containing non atomic DSLFunctionDef.
        """
        reduced_dsl_function_def_partition = []
        reduced_dsl_function_def_partition_elements: List[
            Tuple[DSLFunctionDef, _ImplementationElementOptional]
        ] = []
        (dsl_function_def, current_implementation_element) = dsl_function_def_partition[
            0
        ]
        dsl_function_def_partition.append(
            (
                DSLFunctionDef([(VoidType(), VoidType())]),
                _MissingImplementationElement(),
            ),
        )
        for dsl_function_def_partition_element in dsl_function_def_partition:
            (_, next_implementation_element) = dsl_function_def_partition_element
            if next_implementation_element != current_implementation_element:
                reduced_dsl_function_def_partition_elements_composition = [
                    reduced_dsl_function_def_partition_element[0]
                    for reduced_dsl_function_def_partition_element in reduced_dsl_function_def_partition_elements
                ]
                dsl_function_def_tmp = DSLFunctionDef.from_composition(
                    reduced_dsl_function_def_partition_elements_composition
                )
                assert dsl_function_def_tmp is not None
                dsl_function_def = dsl_function_def_tmp
                reduced_dsl_function_def_partition.append(
                    (dsl_function_def, current_implementation_element)
                )
                reduced_dsl_function_def_partition_elements = []
                (_, current_implementation_element) = dsl_function_def_partition_element
            if dsl_function_def_partition_element != dsl_function_def_partition[-1]:
                reduced_dsl_function_def_partition_elements.append(
                    dsl_function_def_partition_element
                )
        return reduced_dsl_function_def_partition

    def supports_function_without_core_function_registry(
        self, dsl_function_def: DSLFunctionDef
    ) -> bool:
        """Checks if the provided DSLFunctionDef is supported in `self` by a registered implementation.

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support.

        Returns:
            True if DSLFunctionDef is supported, otherwise False.
        """
        composition = dsl_function_def.composition_to_list()
        if not all(
            self._supports_atomic_dsl_function_def(atomic_dsl_function_def)
            for atomic_dsl_function_def in composition
        ) or not all(
            all(
                self.supports_function_without_core_function_registry(
                    inner_atomic_dsl_function_def
                )
                for inner_atomic_dsl_function_def in atomic_dsl_function_def.inner_dsl_function_defs
            )
            for atomic_dsl_function_def in composition
            if atomic_dsl_function_def.inner_dsl_function_defs is not None
        ):
            return False
        return True

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        """Checks if a DSL function registry is supported either in `self` or `self.dsl_core_function_registry`.

        Behaviour:
            Creates and reduces partitions analogous to compilation.
            Then checks for corresponding support.

        Args:
            dsl_function_def: The DSLFunctionDef that is checked for support.

        Returns:
            True if DSLFunctionDef is supported, otherwise False.
        """
        dsl_function_def_partition = self.dsl_function_def_partition_to_supported(
            dsl_function_def
        )
        reduced_dsl_function_def_partition = self.reduce_dsl_function_def_partition(
            dsl_function_def_partition
        )
        is_supported = True
        for (
            reduced_dsl_function_def_partition_element
        ) in reduced_dsl_function_def_partition:
            (
                dsl_function_def,
                implementation_element,
            ) = reduced_dsl_function_def_partition_element
            if implementation_element is not None:
                if isinstance(implementation_element, _MissingImplementationElement):
                    is_supported &= self.dsl_core_function_registry.supports_function(
                        dsl_function_def
                    )
                    if dsl_function_def.inner_dsl_function_defs is not None:
                        is_supported &= all(
                            self.supports_function(inner_dsl_function_def)
                            for inner_dsl_function_def in dsl_function_def.inner_dsl_function_defs
                        )
                else:
                    is_supported &= (
                        self.supports_function_without_core_function_registry(
                            dsl_function_def
                        )
                    )
            else:
                raise MissingImplementationIsNoneTypeError()
        return is_supported

    def _compile_inner_function_defs(
        self,
        dsl_function_def: DSLFunctionDef,
    ) -> Optional[List[DSLFunction]]:
        """Compiles each inner DSLFunctionDef of a DSLFunctionDef recursively.

        Args:
            dsl_function_def: The DSLFunctionDef to apply this operation on.

        Returns:
            A list of multiple recusively compiled DSLFunction.
        """
        if (
            dsl_function_def.inner_dsl_function_defs is None
            or len(dsl_function_def.inner_dsl_function_defs) == 0
        ):
            return None
        inner_dsl_functions = []
        for inner_dsl_function_def in dsl_function_def.inner_dsl_function_defs:
            inner_dsl_function = self.compile(inner_dsl_function_def)
            inner_dsl_functions.append(inner_dsl_function)
        return inner_dsl_functions


class MissingImplementationIsNoneTypeError(Exception):
    """Missing implementations should be represented as MissingImplementationElement objects. A None was found instead."""
