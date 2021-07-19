from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple, NoReturn, Optional
import typing
from collections.abc import Callable
from .dsl_function import DSLFunctionDef
from .dsl_types import DSLType, TupleType, ArrayType, BoolType, VoidType


class ComposeTuple(DSLFunctionDef):
    """Constructed with a list of functions, all functions must be compatible with the same input.

    Behavior:
        Pipes the input into all subfunctions, creates a tuple of all results.
    """

    input_argument: Tuple[DSLFunctionDef, ...]
    """Variable length of DSLFunctionDef instances."""

    def __init__(self, *input_argument: DSLFunctionDef):
        """Sets the first DSLFunctionDef in input_argument as self.input_argument and all input arguments as multi_input_argument if existent.

        Initializes known io_configurations.
        """
        multi_input_argument = None
        if len(input_argument) == 0:
            super().__init__([(DSLType(), TupleType(DSLType()))])
            input_argument = None
        else:
            input_argument_types = []
            for i in input_argument:
                if i.active_io_configuration != None:
                    input_argument_types.append(i.active_io_configuration[1])
                else:
                    input_argument_types.append(DSLType())
            super().__init__([(DSLType(), TupleType(*input_argument_types))])
            self.check_composition(*input_argument)
            multi_input_argument = input_argument
            input_argument = input_argument[0]
        self.input_argument = input_argument
        self.multi_input_argument = multi_input_argument

    def check_composition(self, *input_argument: DSLFunctionDef) -> NoReturn:
        input_argument_types = [i.active_io_configuration for i in input_argument]
        if not None in input_argument_types:
            self.active_io_configuration = (
                input_argument_types[0][0],
                TupleType(*[i[1] for i in input_argument_types]),
            )
        else:
            self._postpone_method(self.check_composition, input_argument)


class ComposeArray(DSLFunctionDef):
    """Similar to ComposeTuple, however returns an array instead of a tuple.

    All functions must be compatible with the same input and have the same output.
    """

    input_argument: Tuple[DSLFunctionDef]
    """Variable length of DSLFunctionDef instances."""

    def __init__(self, *input_argument: DSLFunctionDef):
        """Checks if all input arguments have the same output_type.

        Initializes known io_configurations.
        """
        if not all(
            isinstance(i.output_type, type(input_argument[0].output_type))
            for i in input_argument
        ):
            raise Exception("Array elements should to be of uniform type.")
        super().__init__([(None, ArrayType(input_argument[0]))])
        self.input_argument = input_argument


class Const(DSLFunctionDef):
    """Takes a constant value as input.

    Args:
        value: The constant value that is inserted using the Const function.

    Returns:
        Depends on the constant value, might be bool, float or int.

    Behavior:
        Takes no input and returns the specified constant value.
    """

    def __init__(self, value):
        # TODO: Set the second tuple parameter using `value`.
        super().__init__([(VoidType(), DSLType())])
        self.value = value


class PythonFunction(DSLFunctionDef):
    """Can be used to evaluate a Python expression.

    Never handeled by the VSAImplementation.
    Input and output types depend on the provided Python functions and have to be specified.

    Behavior:
        Pipes the input into the provided function, and returns the result.

    Note:
        This should only be used if absolutely necessary, as it has a performance impact.
    """

    python_function: Callable
    """Applied Python function."""

    output_type: DSLType
    """Expected output type of Python function."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef],
        python_function: Callable,
        output_type: DSLType,
    ):
        super().__init__([(DSLType(), output_type)])
        self.check_composition(input_argument)
        self.input_argument = input_argument
        self.python_function = python_function
        self.output_type = output_type


class Ident(DSLFunctionDef):
    """Identity function.

    The `active_io_configuration` is defined by `input_argument`.

    Behavior:
        Returns the input value.

    Note:
        Most likely used in combination with Permutate.
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        """The `active_io_configuration` of `input_argument` is inherited if existent."""
        if input_argument == None:
            super().__init__([(DSLType(), DSLType())])
        else:
            super().__init__(input_argument.io_configurations)
            self.check_composition(input_argument)
        self.input_argument = input_argument

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> NoReturn:
        if input_argument.active_io_configuration != None:
            self.active_io_configuration = input_argument.active_io_configuration
        else:
            self._postpone_method(self.check_composition, (input_argument,))

    def with_input(self, input_type: DSLType) -> Ident:
        io_configuration = next(
            (i for i in self.io_configurations if input_type.is_subtype_of(i[0])), None
        )
        if io_configuration != None:
            self.active_io_configuration = (input_type, input_type)
        else:
            raise Exception(
                "Function input type is not compatible with given input type."
            )
        return self


class Perm(DSLFunctionDef):
    """Permutates a TupleType input by applying a specified permutation.

    Behavior:
        For example, if the input type is (int, float), and the indices is [0, 1, 0], the output type is (int, float, int).
    """

    permutation: List[int]
    """The permutation to apply on the input tuple."""

    def __init__(
        self, permutation: List[int], input_argument: Optional[DSLFunctionDef] = None
    ):
        super().__init__([(TupleType(DSLType()), DSLType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument
        self.permutation = permutation


class Foreach(DSLFunctionDef):
    """Calls a function foreach element of an input array.

    Note:
        If parallel is set to True, the foreach loop might be executed in parallel.

    Returns:
        VoidType if function output type is not given.
    """

    input_argument: Optional[DSLFunctionDef]
    """ArrayType is output in `active_io_configuration`."""

    function: DSLFunctionDef
    """Function that is applied for each element."""

    def __init__(
        self,
        function: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
        parallel=False,
    ):
        """`function` output type is used to set """
        super().__init__([(ArrayType(DSLType()), function.active_io_configuration[1])])
        self.check_composition(input_argument)
        self.input_argument = input_argument
        self.function = function


class If(DSLFunctionDef):
    """Input is piped into condition, if true the original input is piped into if_function, otherwise piped into else_function.

    Input type of condition, if_function and else_function have to be compatible.
    Output type of if_function and else_function have to be compatible.
    Default value vor else_function is Ident().
    """

    input_argument: Optional[DSLFunctionDef]
    """Tuple with BoolType at the first index."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(TupleType(BoolType(), DSLType(), DSLType()), DSLType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Seq(DSLFunctionDef):
    """Sequentially executes several statements on the same input data.

    All but the last subfunction should have the output type VoidType, if not they are wrapped in a Permutate which returns nothing.

    Behavior:
        Calls all functions in order on the input value, retuns the result of the last function.
    """

    input_argument: Tuple[DSLFunctionDef]
    """Is used as input for all subfunctions."""

    def __init__(self, *input_argument: DSLFunctionDef):
        """Sets the first DSLFunctionDef in input_argument as self.input_argument and all input arguments as multi_input_argument if existent.

        Initializes known io_configurations.
        """
        multi_input_argument = None
        if len(input_argument) == 0:
            super().__init__([(DSLType(), DSLType())])
            input_argument = None
        else:
            input_argument_types = []
            for i in input_argument:
                if i.active_io_configuration != None:
                    input_argument_types.append(i.active_io_configuration[1])
                else:
                    input_argument_types.append(DSLType())
            super().__init__([(DSLType(), input_argument_types[-1])])
            self.check_composition(*input_argument)
            multi_input_argument = input_argument
            input_argument = input_argument[0]
        self.input_argument = input_argument
        self.multi_input_argument = multi_input_argument

    def check_composition(self, *input_argument: DSLFunctionDef) -> NoReturn:
        input_argument_types = [i.active_io_configuration for i in input_argument]
        if not None in input_argument_types:
            self.active_io_configuration = (
                input_argument_types[0][0],
                input_argument_types[-1][1],
            )
        else:
            self._postpone_method(self.check_composition, input_argument)
