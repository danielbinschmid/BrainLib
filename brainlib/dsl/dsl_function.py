from __future__ import annotations
from typing import List, Tuple, Optional, Any
from collections.abc import Callable
from .dsl_types import DSLType
from copy import copy
import brainlib.dsl.core_functions as core_functions
import brainlib.dsl.math_functions as math_functions


class DSLFunctionDef:
    """Template for all specific DSLFunctionDef.

    Works with a list of `io_configurations` to define input/output constraints.
    """

    io_configurations: List[Tuple[DSLType, DSLType]]
    """List of `io_configurations`.

    The possible input and output configurations that the specific atomic DSLFunction supports."""

    input_argument: Optional[DSLFunctionDef]
    """Function input argument. Usually passed from subclass."""

    inner_dsl_function_defs: Optional[List[DSLFunctionDef]]
    """Specific inner DSLFunctionDef for compilation usage."""

    active_io_configuration: Optional[Tuple[DSLType, DSLType]]
    """A specific input and output configuration that is set due to outer constraints."""

    postponed_methods: List[Tuple[Callable, Tuple]]
    """Methods that need to be reinvoked later, due to missing information."""

    def __init__(
        self,
        io_configurations: List[Tuple[DSLType, DSLType]],
        input_argument: Optional[DSLFunctionDef] = None,
        inner_dsl_function_defs: Optional[List[DSLFunctionDef]] = None,
    ):
        """Creates a new DSLFunctionDef

        Behavior:
            TODO: Checks if `io_configurations` do not contain any splits.

        Args:
            io_configurations: List of `io_configurations`.
            input_argument: Function input argument. Usually passed from subclass.
            inner_dsl_function_defs: Specific inner DSLFunctionDef for compilation usage.
        """
        self.io_configurations = io_configurations
        self.input_argument = input_argument
        self.inner_dsl_function_defs = inner_dsl_function_defs
        self.active_io_configuration = None
        self.postponed_methods = []

    @staticmethod
    def from_composition(composition: List[DSLFunctionDef]) -> Optional[DSLFunctionDef]:
        """Constructs a composed DSLFunctionDef out of a composition.

        Args:
            composition: The given composition including functions that need to be atomic.

        Returns:
            A composed DSLFunctionDef.
        """
        if len(composition) == 0:
            return None
        dsl_function_def = composition[0]
        outer_dsl_function_def = dsl_function_def
        if len(composition) > 1:
            for atomic_dsl_function_def in composition[1:]:
                dsl_function_def.input_argument = atomic_dsl_function_def
                dsl_function_def = dsl_function_def.input_argument
        return outer_dsl_function_def

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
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
        inner_dsl_function_def = other.traverse_to_inner()
        inner_dsl_function_def.check_composition(self)
        inner_dsl_function_def.input_argument = self
        composition = other.composition_to_non_atomic_list()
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
            A permutatation is return with `key`, a tuple with one element, as the argument.
        """
        return core_functions.Perm(self, permutation=list(key))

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
            return core_functions.Perm(self, list(range(lower_bound, upper_bound)))
        self._postpone_method(self.__getslice__, (lower_bound, upper_bound))
        return self

    def __add__(self, other: DSLFunctionDef) -> math_functions.Add:
        return math_functions.Add([self, other])

    def __sub__(self, other: DSLFunctionDef) -> math_functions.Sub:
        return math_functions.Sub([self, other])

    def __mul__(self, other: DSLFunctionDef) -> math_functions.Mul:
        return math_functions.Mul([self, other])

    def __truediv__(self, other: DSLFunctionDef) -> math_functions.TrueDiv:
        return math_functions.TrueDiv([self, other])

    def __floordiv__(self, other: DSLFunctionDef) -> math_functions.FloorDiv:
        return math_functions.FloorDiv([self, other])

    def __and__(self, other: DSLFunctionDef) -> math_functions.And:
        return math_functions.And((self, other))

    def __or__(self, other: DSLFunctionDef) -> math_functions.Or:
        return math_functions.Or((self, other))

    def __xor__(self, other: DSLFunctionDef) -> math_functions.Xor:
        return math_functions.Xor((self, other))

    def __invert__(self) -> math_functions.Not:
        return math_functions.Not(self)

    def __lt__(self, other: DSLFunctionDef) -> math_functions.LesserThan:
        return math_functions.LesserThan((self, other))

    def __le__(self, other: DSLFunctionDef) -> math_functions.LesserEquals:
        return math_functions.LesserEquals((self, other))

    def __gt__(self, other: DSLFunctionDef) -> math_functions.GreaterThan:
        return math_functions.GreaterThan((self, other))

    def __ge__(self, other: DSLFunctionDef) -> math_functions.GreaterEquals:
        return math_functions.GreaterEquals((self, other))

    def __eq__(self, other: DSLFunctionDef) -> math_functions.Equals:
        return math_functions.Equals((self, other))

    def __ne__(self, other: DSLFunctionDef) -> math_functions.NotEquals:
        return math_functions.NotEquals((self, other))

    def _postpone_method(self, method: Callable, parameters: Tuple) -> None:
        """Method execution can be postponed to ensure syntax tree parsing correctness.

        Args:
            method: Pointer to the internal method.
            parameters: Method parameters wrapped in a tuple.

        Raises:
            AlreadyPostponedMethodError: Method can only be postponed ones to prevent infinite loops.
        """
        if method in [
            postponed_method[0] for postponed_method in self.postponed_methods
        ]:
            raise AlreadyPostponedMethodError()
        else:
            self.postponed_methods.append((method, parameters))

    def _continue_method(self, method: Callable) -> None:
        """Continues a postponed method execution.

        Args:
            method: Pointer to the internal method to continue.

        Behavior:
            Acts like `pass` if the input parameter `method` is not part of `self.postponed_methods`.
        """
        queried_method, parameters = next(
            (
                postponed_method
                for postponed_method in self.postponed_methods
                if postponed_method[0] == method
            ),
            (None, None),
        )
        if queried_method is not None:
            self.postponed_methods.remove((queried_method, parameters))
            assert parameters is not None
            queried_method(*parameters)

    def traverse_to_inner(self) -> DSLFunctionDef:
        """
        Returns:
            Tuple of most inner atomic `dsl_function_def`.
        """
        dsl_function_def = self
        while dsl_function_def.input_argument is not None:
            dsl_function_def = dsl_function_def.input_argument
        return dsl_function_def

    def composition_to_list(self) -> List[DSLFunctionDef]:
        """Iterates from top to bottom through `input_argument` and adds
        all DSLFunctionDef to a list, which is then returned.

        Behaviour:
            All list elements are atomized DSLFunctionDef.
            Creates a copy for each atomic DSLFunctionDef.

        Returns:
            Composition of atomic `dsl_function_def`.
        """
        dsl_function_def = self
        composition = []
        atomic_dsl_function_def = dsl_function_def.to_atomic_dsl_function_def()
        composition.append(atomic_dsl_function_def)
        while dsl_function_def.input_argument is not None:
            atomic_dsl_function_def = (
                dsl_function_def.input_argument.to_atomic_dsl_function_def()
            )
            composition.append(atomic_dsl_function_def)
            dsl_function_def = dsl_function_def.input_argument
        return composition

    def composition_to_non_atomic_list(self) -> List[DSLFunctionDef]:
        """Behaves as `composition_to_list` without atomizing DSLFunctionDef instances
        before adding them to the list.

        Behaviour:
            The hierarchy of each DSLFunctionDef with its corresponding `input_argument` parameter is kept.

        Returns:
            Composition of non-atomic `dsl_function_def`.
        """
        dsl_function_def = self
        composition = []
        composition.append(dsl_function_def)
        while dsl_function_def.input_argument is not None:
            composition.append(dsl_function_def.input_argument)
            dsl_function_def = dsl_function_def.input_argument
        return composition

    def composition_with_inner_dsl_function_defs_to_list(self) -> List[DSLFunctionDef]:
        """Creates a list of all recursive inner functions.

        Behaviour:
            Similar to `composition_to_list`, with respect to DSLFunctionDef inner functions.

        Returns:
            Composition of atomic DSLFunctionDef.
        """

        def recursive_query(
            dsl_function_def: DSLFunctionDef,
            inner_dsl_function_defs: Optional[List[DSLFunctionDef]] = None,
        ) -> List[DSLFunctionDef]:
            """Recursive helper function.

            Behaviour:
                Preorder traversal of inner DSLFunctionDef instances.

            Args:
                dsl_function_def: DSLFunctionDef input to recurse.
                inner_dsl_function_defs: A list to append inner_dsl_function_defs recursively.

            Returns:
                List of atomic DSLFunctionDef.
            """
            if inner_dsl_function_defs is None:
                inner_dsl_function_defs = []
            for atomic_dsl_function_def in dsl_function_def.composition_to_list():
                inner_dsl_function_defs.append(atomic_dsl_function_def)
                if atomic_dsl_function_def.inner_dsl_function_defs is not None:
                    for (
                        inner_dsl_function_def
                    ) in atomic_dsl_function_def.inner_dsl_function_defs:
                        recursive_query(inner_dsl_function_def, inner_dsl_function_defs)
            return inner_dsl_function_defs

        return recursive_query(self)

    def to_atomic_dsl_function_def(self) -> DSLFunctionDef:
        """Removes all internal DSLFunctionDef by creating a new instance of itself,
        without the `input_argument`.

        Behaviour:
            Creates a deepcopy for each atomic DSLFunctionDef.

        Returns:
            An atomic version of `self`
        """
        atomic_dsl_function_def = copy(self)
        atomic_dsl_function_def.input_argument = None
        return atomic_dsl_function_def

    def cut_dsl_function_def(
        self,
        depth: int,
    ) -> Tuple[Optional[DSLFunctionDef], Optional[DSLFunctionDef]]:
        """Cuts DSLFunctionDef at input argument.

        Args:
            depth: The depth where to cut the non atomic DSLFunctionDef.

        Returns:
            A tuple of both DSLFunctionDef pieces
        """
        composition = self.composition_to_list()
        outer_composition = composition[:depth]
        inner_composition = composition[depth:]
        self.input_argument = None
        outer_dsl_function_def = DSLFunctionDef.from_composition(outer_composition)
        inner_dsl_function_def = DSLFunctionDef.from_composition(inner_composition)
        return (outer_dsl_function_def, inner_dsl_function_def)


class IncompatibleFunctionInputError(ValueError):
    """Function input type is not compatible with given input type."""


class IncompatibleCompositionError(ValueError):
    """Input function output type is not matching up function input type."""


class AlreadyPostponedMethodError(PermissionError):
    """Method was already postponed, something most likely went wrong in DSLFunction construction."""


class DoubleBranchingError(RecursionError):
    """Maximum recursion depth in compilation exceeded. Branching of a maximum depth of one is allowed."""


DSLFunction = Callable
"""Executable that is returned after DSLFunctionDef compilation."""
