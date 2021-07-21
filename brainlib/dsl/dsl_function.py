from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple, Any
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

    input_argument: Any
    """Function input argument. Usually passed from subclass."""

    active_io_configuration: Tuple[DSLType, DSLType]
    """A specific input and output configuration that is set due to outer constraints."""

    postponed_methods: List[Callable]
    """Methods that need to be reinvoked later, due to missing information."""

    key: int
    """Tuple output of a DSLFunction can be mapped to a specific element using key as the index."""

    def __init__(
        self,
        io_configurations: List[Tuple[DSLType, DSLType]],
        input_argument: DSLFunctionDef,
    ):
        """
        Behavior:
            TODO: Checks if `io_configurations` do not contain any splits.
        """
        self.io_configurations = io_configurations
        self.input_argument = input_argument
        self.active_io_configuration = None
        self.postponed_methods = []
        self.key = None

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        """Checks if the composed DSLFunctionDef is type safe.

        Behavior:
            If `input_argument == None`, then the composition is correct so far and this method passes.
            If `input_argument` has no `active_io_configuration`, then this method has to be postponed.
        """
        if input_argument != None:
            if input_argument.active_io_configuration != None:
                io_configuration = next(
                    (
                        i
                        for i in self.io_configurations
                        if i[0].is_subtype_of(input_argument.active_io_configuration[1])
                    ),
                    None,
                )
                if io_configuration != None:
                    self.active_io_configuration = io_configuration
                else:
                    raise Exception(
                        "Input function output type is not matching up function input type."
                    )
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def with_input(self, input_type: DSLType) -> DSLFunctionDef:
        """Used as header for DSLFunctionDef, to define which input type should be checked during construction."""
        io_configuration = next(
            (i for i in self.io_configurations if input_type.is_subtype_of(i[0])), None
        )
        if io_configuration != None:
            self.active_io_configuration = io_configuration
        else:
            raise Exception(
                "Function input type is not compatible with given input type."
            )
        return self

    def __rshift__(self, other: DSLFunctionDef) -> DSLFunctionDef:
        """Overload to act as composition operator.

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

    def __getitem__(self, key: int) -> DSLFunctionDef:
        """Only applicable if output type is a TupleType.

        Args:
            key: Tuple index that the output is mapped to.

        Behavior:
            Sets the key parameter and adapts the output type.
            This operation will be postponed if `self.active_io_configuration` is not set.
        """
        if self.active_io_configuration != None:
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
                raise Exception(
                    "Arrays are not supported. Please use 'TupleType' for indexing."
                )
            else:
                raise Exception(
                    "No index needed for singular type. Can be removed in the DSLFunction description."
                )
            return self >> core_functions.Ident()
        self._postpone_method(self.__getitem__, (key,))
        return self

    def _postpone_method(self, method: Callable, parameters: Tuple) -> None:
        """Method execution can be postponed to ensure syntax tree parsing correctness.

        Args:
            method: Pointer to the internal method.
            parameters: Method parameters wrapped in a tuple.
        """
        if method in [i[0] for i in self.postponed_methods]:
            raise Exception(
                "Method was already postponed, something went wrong in DSLFunction construction."
            )
        else:
            self.postponed_methods.append((method, parameters))

    def _continue_method(self, method: Callable) -> None:
        """Continues a postponed method execution.

        Args:
            method: Pointer to the internal method to continue.

        Behavior:
            Acts like `pass` if the input parameter `method` is not part of `self.postponed_methods`.
        """
        method, parameters = next(
            (i for i in self.postponed_methods if i[0] == method), (None, None)
        )
        if method != None:
            self.postponed_methods.remove((method, parameters))
            method(*parameters)

    def traverse_to_inner(self) -> Tuple[DSLFunctionDef, ...]:
        """
        Returns:
            Tuple of most inner atomic `dsl_function_def`.
        """
        dsl_function_def = self
        while dsl_function_def.input_argument != None:
            if hasattr(dsl_function_def, "multi_input_argument"):
                if dsl_function_def.multi_input_argument != None:
                    print(dsl_function_def.multi_input_argument)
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
        while dsl_function_def.input_argument != None:
            if hasattr(dsl_function_def, "multi_input_argument"):
                if dsl_function_def.multi_input_argument != None:
                    composition.extend(dsl_function_def.multi_input_argument)
            else:
                composition.append(dsl_function_def.input_argument)
            dsl_function_def = dsl_function_def.input_argument
        return composition


class DSLFunction:
    """Executable that is returned after DSLFunctionDef compilation."""

    def __call__(input_argument) -> Any:
        raise NotImplementedError
