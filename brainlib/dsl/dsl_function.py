from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple, Optional, Any
import typing
from collections.abc import Callable
from .dsl_types import DSLType, TupleType, ArrayType
import brainlib.dsl.core_functions as core_functions


class DSLFunctionDef:
    """Template for all specific DSLFunctionDef.

    Works with a list of `io_configurations` to define input/output constraints.
    """

    io_configurations: List[Tuple[DSLType, DSLType]]
    """List of `io_configurations`.

    The possible input and output configurations that the specific atomic DSLFunction supports."""

    input_argument: Optional[DSLFunctionDef]
    """Function input argument. Usually passed from subclass."""

    multi_input_argument: Optional[Tuple[DSLFunctionDef, ...]]
    """Complete set of input arguments, given by constructor."""

    active_io_configuration: Tuple[DSLType, DSLType]
    """A specific input and output configuration that is set due to outer constraints."""

    postponed_methods: List[Callable]
    """Methods that need to be reinvoked later, due to missing information."""

    key: Optional[int]
    """Tuple output of a DSLFunction can be mapped to a specific element using key as the index."""

    def __init__(
        self,
        io_configurations: List[Tuple[DSLType, DSLType]],
        input_argument: Optional[DSLFunctionDef] = None,
        multi_input_argument: Optional[Tuple[DSLFunctionDef, ...]] = None,
    ):
        """
        Behavior:
            TODO: Checks if `io_configurations` do not contain any splits.
        """
        self.io_configurations = io_configurations
        self.input_argument = input_argument
        self.multi_input_argument = multi_input_argument
        self.active_io_configuration = None
        self.postponed_methods = []
        self.key = None

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        """Checks if the composed DSLFunctionDef is type safe.

        Args:
            input_argument: DSLFunctionDef that is checked type safety upon.

        Behavior:
            If `input_argument is None`, then the composition is correct so far and this method passes.
            If `input_argument` has no `active_io_configuration`, then this method has to be postponed.

        Raises:
            ValueError: Composition is not valid. Input function output type is not compatible with function input type.
        """
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                io_configuration = next(
                    (
                        io_configuration
                        for io_configuration in self.io_configurations
                        if io_configuration[0].is_subtype_of(
                            input_argument.active_io_configuration[1]
                        )
                    ),
                    None,
                )
                if io_configuration is not None:
                    self.active_io_configuration = io_configuration
                else:
                    raise IncompatibleCompositionError()
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def with_input(self, input_type: DSLType) -> DSLFunctionDef:
        """Used as header for DSLFunctionDef, to define which input type should be checked during construction.

        Args:
            input_type: Specific input type that is used as the header DSLType.

        Returns:
            self

        Raises:
            IncompatibleFunctionInputError: No type can be matched to the given input type out of exisiting `self.io_conficurations`.
        """
        io_configuration = next(
            (
                io_configuration
                for io_configuration in self.io_configurations
                if input_type.is_subtype_of(io_configuration[0])
            ),
            None,
        )
        if io_configuration is not None:
            self.active_io_configuration = io_configuration
        else:
            raise IncompatibleFunctionInputError()
        return self

    def __rshift__(self, other: DSLFunctionDef) -> DSLFunctionDef:
        """Overload to act as composition operator.

        Args:
            other: The outer DSLFunctionDef.

        Returns:
            other: The outer DSLFunctionDef.

        Behavior:
            g(x) >> f() is equivalent to f(g(x)).
        """
        inner = other.traverse_to_inner()
        for dsl_function_def in inner:
            dsl_function_def.check_composition(self)
            dsl_function_def.input_argument = self
        composition = other.composition_to_list()
        for dsl_function_def in reversed(composition):
            dsl_function_def._continue_method(dsl_function_def.check_composition)
        other._continue_method(other.__getitem__)
        return other

    def __getitem__(self, *key: int) -> DSLFunctionDef:
        """Only applicable if output type is a TupleType.

        Args:
            key: Tuple index that the output is mapped to.

        Returns:
            self: Altered to apply `key`.

        Behavior:
            Sets the key parameter and adapts the output type.
            A permutation is created for tuple inputs `len(key) != 1`.
            This operation will be postponed if `self.active_io_configuration` is not set.

        Raises:
            ValueError: ArrayType instances cannot be indexed due to their unknown length during compile time.
            SingularTypeIndexingErrors: It is not possible to apply an index to other outputs than TupleType,
            in this cases types with no multiplicity.
        """
        if len(key) == 1:
            # TODO: Evaluate possibilies to represent this case as a permutation as well.
            key = key[0]
            if self.active_io_configuration is not None:
                if isinstance(self.active_io_configuration[1], TupleType):
                    if key < 0 or key >= len(self.active_io_configuration[1].dsl_types):
                        raise IndexError("Index out of bounds.")
                    io_configuration = (
                        self.active_io_configuration[0],
                        self.active_io_configuration[1].dsl_types[key],
                    )
                    self.active_io_configuration = io_configuration
                    self.key = key
                elif isinstance(self.active_io_configuration[1], ArrayType):
                    raise ValueError(
                        "Arrays are not supported. Please use 'TupleType' for indexing."
                    )
                else:
                    raise SingularTypeIndexingError()
                return self >> core_functions.Ident()
            self._postpone_method(self.__getitem__, (key,))
            return self
        return core_functions.Perm(key, self)

    def __getslice__(self, lower_bound: int, upper_bound: int) -> DSLFunctionDef:
        """Only applicable if output type is a TupleType.

        Args:
            lower_bound: Lower bound of the slice.
            upper_bound. Upper bound of the slice.

        Returns:
            self: Wrapped in a permutation to apply `lower_bound` and `upper_bound`.

        Behavior:
            Creates a permutation according to the bounds.
            This operation will be postponed if `self.active_io_configuration` is not set.
        """
        if self.active_io_configuration is not None:
            return core_functions.Perm(range(lower_bound, upper_bound), self)
        self._postpone_method(self.__getslice__, (lower_bound, upper_bound))
        return self

    def _postpone_method(self, method: Callable[Any], parameters: Tuple) -> None:
        """Method execution can be postponed to ensure syntax tree parsing correctness.

        Args:
            method: Pointer to the internal method.
            parameters: Method parameters wrapped in a tuple.

        Raises:
            AlreadyPostponedMethodError: Method can only be postponed ones to prevent infinite loops.
        """
        if method in [i[0] for i in self.postponed_methods]:
            raise AlreadyPostponedMethodError()
        else:
            self.postponed_methods.append((method, parameters))

    def _continue_method(self, method: Callable[Any]) -> None:
        """Continues a postponed method execution.

        Args:
            method: Pointer to the internal method to continue.

        Behavior:
            Acts like `pass` if the input parameter `method` is not part of `self.postponed_methods`.
        """
        method, parameters = next(
            (
                postponed_method
                for postponed_method in self.postponed_methods
                if postponed_method[0] == method
            ),
            (None, None),
        )
        if method is not None:
            self.postponed_methods.remove((method, parameters))
            method(*parameters)

    def traverse_to_inner(self) -> Tuple[DSLFunctionDef, ...]:
        """
        Returns:
            Tuple of most inner atomic `dsl_function_def`.
        """
        dsl_function_def = self
        while dsl_function_def.input_argument is not None:
            if dsl_function_def.multi_input_argument is not None:
                return dsl_function_def.multi_input_argument
            dsl_function_def = dsl_function_def.input_argument
        return (dsl_function_def,)

    def composition_to_list(self) -> List[DSLFunctionDef]:
        """
        Returns:
            Composition of atomic `dsl_function_def`.
        """
        dsl_function_def = self
        composition = []
        composition.append(dsl_function_def)
        while dsl_function_def.input_argument is not None:
            if dsl_function_def.multi_input_argument is not None:
                composition.extend(dsl_function_def.multi_input_argument)
            else:
                composition.append(dsl_function_def.input_argument)
            dsl_function_def = dsl_function_def.input_argument
        return composition


class IncompatibleFunctionInputError(ValueError):
    """Function input type is not compatible with given input type."""


class IncompatibleCompositionError(ValueError):
    """Input function output type is not matching up function input type."""


class SingularTypeIndexingError(ValueError):
    """No index needed for singular type. Can be removed in the DSLFunction description."""


class AlreadyPostponedMethodError(PermissionError):
    """Method was already postponed, something most likely went wrong in DSLFunction construction."""


class DSLFunction:
    """Executable that is returned after DSLFunctionDef compilation."""

    def __call__(input_argument) -> Any:
        raise NotImplementedError
