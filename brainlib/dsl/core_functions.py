from __future__ import annotations
from typing import List, Tuple, Optional, Union
from collections.abc import Callable
from .dsl_function import DSLFunctionDef, IncompatibleFunctionInputError
from .dsl_types import DSLType, TupleType, ArrayType, BoolType, VoidType
from ..vsa import VectorRef

# TODO: Add VectorRef to this Union.
PythonDSLType = Union[
    None,
    int,
    float,
    bool,
    VectorRef,
    List["PythonDSLType"],
    Tuple["PythonDSLType", ...],
]


class ComposeTuple(DSLFunctionDef):
    """Constructed with a list of functions, all functions must be compatible with the same input.

    Behavior:
        Pipes the input into all subfunctions, creates a tuple of all results.
    """

    def __init__(self, *input_argument: DSLFunctionDef):
        """Sets the first DSLFunctionDef in input_argument as self.input_argument and all input arguments as multi_input_argument if existent.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
        """
        if len(input_argument) == 0:
            super().__init__([(DSLType(), TupleType(DSLType()))])
        else:
            input_argument_types = []
            for input_argument_element in input_argument:
                if input_argument_element.active_io_configuration is not None:
                    input_argument_types.append(
                        input_argument_element.active_io_configuration[1]
                    )
                else:
                    input_argument_types.append(DSLType())
            super().__init__(
                [(DSLType(), TupleType(*input_argument_types))],
                input_argument[0],
                input_argument,
            )
            self.check_composition(*input_argument)

    def check_composition(self, *input_argument: DSLFunctionDef) -> None:
        input_argument_types = [
            input_argument_element.active_io_configuration
            for input_argument_element in input_argument
        ]
        if None not in input_argument_types:
            self.active_io_configuration = (
                input_argument_types[0][0],
                TupleType(
                    *[
                        input_argument_element[1]
                        for input_argument_element in input_argument_types
                    ]
                ),
            )
        else:
            self._postpone_method(self.check_composition, input_argument)


class ComposeArray(DSLFunctionDef):
    """Similar to ComposeTuple, however returns an array instead of a tuple.

    All functions must be compatible with the same input and have the same output.
    """

    def __init__(self, *input_argument: DSLFunctionDef):
        """Checks if all input arguments have the same output_type.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.

        Raises:
            ValueError: ArrayType can only feature one DSLType as its element type. Indicates that multiple DSL types are given.
        """
        if not all(
            isinstance(
                input_argument_element.output_type, type(input_argument[0].output_type)
            )
            for input_argument_element in input_argument
        ):
            raise UniformElementException()
        super().__init__([(None, ArrayType(input_argument[0]))], input_argument)


class UniformElementException(Exception):
    """Array elements should to be of uniform DSLType."""


class Const(DSLFunctionDef):
    """Takes a constant value as input.

    Returns:
        Depends on the constant value, might be bool, float or int.

    Behavior:
        Takes no input and returns the specified constant value.
    """

    value: Optional[PythonDSLType]
    """The constant value that is inserted using the Const function."""

    def __init__(self, value: Optional[PythonDSLType] = None):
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

    python_function: Callable[PythonDSLType]
    """Applied Python function."""

    output_type: DSLType
    """Expected output type of Python function."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef],
        python_function: Callable[PythonDSLType],
        output_type: DSLType,
    ):
        super().__init__([(DSLType(), output_type)], input_argument)
        self.check_composition(input_argument)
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
        if input_argument is None:
            super().__init__([(DSLType(), DSLType())])
        else:
            super().__init__(input_argument.io_configurations, input_argument)
            self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        if input_argument.active_io_configuration is not None:
            self.active_io_configuration = input_argument.active_io_configuration
        else:
            self._postpone_method(self.check_composition, (input_argument,))

    def with_input(self, input_type: DSLType) -> Ident:
        io_configuration = next(
            (
                io_configuration
                for io_configuration in self.io_configurations
                if input_type.is_subtype_of(io_configuration[0])
            ),
            None,
        )
        if io_configuration is not None:
            self.active_io_configuration = (input_type, input_type)
        else:
            raise IncompatibleFunctionInputError()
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
        super().__init__([(DSLType(), DSLType())], input_argument)
        self.permutation = permutation
        self.check_composition(input_argument)

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        if input_argument.active_io_configuration is not None:
            if isinstance(input_argument.active_io_configuration[1], TupleType):
                for key in self.permutation:
                    if key < 0 or key >= len(
                        input_argument.active_io_configuration[1].dsl_types
                    ):
                        raise IndexError("Index out of bounds.")
                if len(self.permutation) == 0:
                    output_type = VoidType()
                elif len(self.permutation) == 1:
                    output_type = input_argument.active_io_configuration[1].dsl_types[
                        key
                    ]
                else:
                    output_type = TupleType(
                        input_argument.active_io_configuration[1].dsl_types[key]
                        for key in self.permutation
                    )
            elif isinstance(input_argument.active_io_configuration[1], ArrayType):
                raise ValueError(
                    "Arrays are not supported. Please use 'TupleType' for indexing."
                )
            else:
                raise SingularTypeIndexingError()
            self.active_io_configuration = (
                input_argument.active_io_configuration[1],
                output_type,
            )
        else:
            self._postpone_method(self.check_composition, (input_argument,))


class SingularTypeIndexingError(ValueError):
    """No index needed for singular type. Can be removed in the DSLFunction description."""


class Foreach(DSLFunctionDef):
    """Calls a function foreach element of an input array.

    Note:
        If parallel is set to True, the foreach loop might be executed in parallel.

    Returns:
        VoidType if function output type is not given.
    """

    function: DSLFunctionDef
    """Function that is applied for each element."""

    parallel: bool
    """Defines if functions can be iterated in parallel."""

    def __init__(
        self,
        function: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
        parallel: bool = False,
    ):
        """`function` output type is used to set."""
        super().__init__(
            [(ArrayType(DSLType()), function.active_io_configuration[1])],
            input_argument,
        )
        self.check_composition(input_argument)
        self.function = function
        self.parallel = parallel


class If(DSLFunctionDef):
    """Input is piped into condition, if true the original input is piped into if_function, otherwise piped into else_function.

    Input type of condition, if_function and else_function have to be compatible.
    Output type of if_function and else_function have to be compatible.
    Default value vor else_function is Ident().
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(TupleType(BoolType(), DSLType(), DSLType()), DSLType())], input_argument
        )
        self.check_composition(input_argument)


class Seq(DSLFunctionDef):
    """Sequentially executes several statements on the same input data.

    All but the last subfunction should have the output type VoidType, if not they are wrapped in a Permutate which returns nothing.

    Behavior:
        Calls all functions in order on the input value, retuns the result of the last function.
    """

    def __init__(self, *input_argument: DSLFunctionDef):
        """Sets the first DSLFunctionDef in input_argument as self.input_argument and all input arguments as multi_input_argument if existent.

        Initializes known io_configurations.
        """
        if len(input_argument) == 0:
            super().__init__([(DSLType(), DSLType())])
        else:
            input_argument_types = []
            for input_argument_element in input_argument:
                if input_argument_element.active_io_configuration is not None:
                    input_argument_types.append(
                        input_argument_element.active_io_configuration[1]
                    )
                else:
                    input_argument_types.append(DSLType())
            super().__init__(
                [(DSLType(), input_argument_types[-1])],
                input_argument[0],
                input_argument,
            )
            self.check_composition(*input_argument)

    def check_composition(self, *input_argument: DSLFunctionDef) -> None:
        input_argument_types = [
            input_argument_element.active_io_configuration
            for input_argument_element in input_argument
        ]
        if None not in input_argument_types:
            self.active_io_configuration = (
                input_argument_types[0][0],
                input_argument_types[-1][1],
            )
        else:
            self._postpone_method(self.check_composition, input_argument)
