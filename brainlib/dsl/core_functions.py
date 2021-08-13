from __future__ import annotations
from typing import List, Tuple, Optional, Union
from collections.abc import Callable
from .dsl_function import (
    DSLFunctionDef,
    IncompatibleFunctionInputError,
    IncompatibleCompositionError,
)
from .dsl_types import DSLType, TupleType, ArrayType, BoolType, VoidType
from ..vsa import VectorRef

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

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        inner_dsl_function_defs: Optional[Tuple[DSLFunctionDef, ...]] = None,
    ):
        """Sets input_argument as self.input_argument.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: Optional DSLFunctions as templates for tuple composition.
        """
        if inner_dsl_function_defs is None:
            inner_dsl_function_defs = tuple()
        if input_argument is None:
            super().__init__(
                [(DSLType(), TupleType(DSLType()))],
                inner_dsl_function_defs=inner_dsl_function_defs,
            )
        else:
            output_argument_types = [
                DSLType() for inner_dsl_function_def in inner_dsl_function_defs
            ]
            super().__init__(
                [(DSLType(), TupleType(*output_argument_types))],
                input_argument,
                inner_dsl_function_defs,
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        if input_argument.active_io_configuration is not None:
            activated_inner_dsl_function_defs = []
            for inner_dsl_function_def in self.inner_dsl_function_defs:
                activated_inner_dsl_function_defs.append(
                    input_argument >> inner_dsl_function_def
                )
            output_argument_types = [
                activated_inner_dsl_function_def.active_io_configuration[1]
                for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
            ]
            self.active_io_configuration = (
                input_argument.active_io_configuration[1],
                TupleType(*output_argument_types),
            )
        else:
            self._postpone_method(self.check_composition, input_argument)


class ComposeArray(DSLFunctionDef):
    """Similar to ComposeTuple, however returns an array instead of a tuple.

    All functions must be compatible with the same input and have the same output.
    """

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        inner_dsl_function_defs: Optional[Tuple[DSLFunctionDef, ...]] = None,
    ):
        """Sets input_argument as self.input_argument.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: Optional DSLFunctions as templates for tuple composition.
        """
        if inner_dsl_function_defs is None:
            inner_dsl_function_defs = tuple()
        if input_argument is None:
            super().__init__(
                [(DSLType(), ArrayType(DSLType()))],
                inner_dsl_function_defs=inner_dsl_function_defs,
            )
        else:
            super().__init__(
                [(DSLType(), ArrayType(DSLType()))],
                input_argument,
                inner_dsl_function_defs,
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        """Additionally checks if all input arguments have the same output_type.

        Args:
            input_argument: DSLFunctionDef that is checked type safety upon.
        """
        if input_argument.active_io_configuration is not None:
            activated_inner_dsl_function_defs = []
            for inner_dsl_function_def in self.inner_dsl_function_defs:
                activated_inner_dsl_function_defs.append(
                    input_argument >> inner_dsl_function_def
                )
            output_argument_types = [
                activated_inner_dsl_function_def.active_io_configuration[1]
                for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
            ]
            if not all(
                output_argument_type.is_subtype_of(output_argument_types[0])
                for output_argument_type in output_argument_types
            ):
                raise UniformElementError()
            self.active_io_configuration = (
                input_argument.active_io_configuration[1],
                TupleType(*output_argument_types),
            )
        else:
            self._postpone_method(self.check_composition, input_argument)


class UniformElementError(Exception):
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
        self.with_input(VoidType())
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

    io_configuration: Tuple[DSLType, DSLType]
    """Expected input and output type of Python function."""

    def __init__(
        self,
        python_function: Callable[PythonDSLType],
        io_configuration: Tuple[DSLType, DSLType],
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        if input_argument is None:
            super().__init__([io_configuration])
        else:
            super().__init__([io_configuration], input_argument)
            self.check_composition(input_argument)
        self.python_function = python_function
        self.io_configuration = io_configuration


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
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        permutation: Optional[List[int]] = None,
    ):
        """
        Behaviour:
            Sets optional permutation if existing.
            Otherwise a None-like permutation is applied, hence the output type is of VoidType.
        """
        super().__init__([(DSLType(), DSLType())], input_argument)
        if permutation is None:
            permutation = []
        self.permutation = permutation
        if input_argument is not None:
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
                if len(self.permutation) == 1:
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
                if len(self.permutation) == 0:
                    output_type = VoidType()
                else:
                    raise SingularTypeError()
            if len(self.permutation) == 0:
                output_type = VoidType()
            self.active_io_configuration = (
                input_argument.active_io_configuration[1],
                output_type,
            )
        else:
            self._postpone_method(self.check_composition, (input_argument,))


class SingularTypeError(ValueError):
    """Operation cannot be applied on singular type. It must support one or more of the following types: TupleType, ArrayType"""


class Foreach(DSLFunctionDef):
    """Calls a function foreach element of an input array.

    Note:
        If parallel is set to True, the foreach loop might be executed in parallel.

    Returns:
        VoidType if function output type is not given. Otherwise an array of function outputs.
    """

    dsl_function_def: DSLFunctionDef
    """Function that is applied for each element."""

    parallel: bool
    """Defines if functions can be iterated in parallel."""

    def __init__(
        self,
        dsl_function_def: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
        parallel: bool = False,
    ):
        """`function` output type is used to set."""
        if input_argument is None:
            super().__init__([(ArrayType(DSLType()), DSLType())])
        else:
            super().__init__(
                [(ArrayType(DSLType()), DSLType())],
                input_argument,
            )
            self.check_composition(input_argument)
        self.dsl_function_def = dsl_function_def
        self.parallel = parallel

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        if input_argument.active_io_configuration is not None:
            if isinstance(input_argument.active_io_configuration[1], ArrayType):
                input_type = input_argument.active_io_configuration[1].dsl_type
                dsl_function_def = (
                    Ident().with_input(input_type) >> self.dsl_function_def
                )
                if dsl_function_def.active_io_configuration[1].is_subtype_of(
                    VoidType()
                ):
                    output_type = VoidType()
                else:
                    output_type = ArrayType(dsl_function_def.active_io_configuration[1])
                self.active_io_configuration = (input_type, output_type)
            elif isinstance(input_argument.active_io_configuration[1], TupleType):
                raise ValueError(
                    "Tuples are not supported. Please use 'ArrayType' as input."
                )
            else:
                raise SingularTypeError()
        else:
            self._postpone_method(self.check_composition, (input_argument,))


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
        Calls all functions in order on the input value, returns the result of the last function.
    """

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        inner_dsl_function_defs: Optional[Tuple[DSLFunctionDef, ...]] = None,
    ):
        """Sets input_argument as self.input_argument and all inner_dsl_function_defs.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: DSLFunctions as templates for sequential execution.
        """
        if inner_dsl_function_defs is None:
            inner_dsl_function_defs = tuple()
        self.inner_dsl_function_defs = inner_dsl_function_defs
        if input_argument is None:
            super().__init__(
                [(DSLType(), DSLType())],
                inner_dsl_function_defs=inner_dsl_function_defs,
            )
        else:
            super().__init__(
                [(DSLType(), DSLType())], input_argument, inner_dsl_function_defs
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: DSLFunctionDef) -> None:
        if input_argument.active_io_configuration is not None:
            activated_inner_dsl_function_defs = []
            for inner_dsl_function_def in self.inner_dsl_function_defs:
                activated_inner_dsl_function_defs.append(
                    input_argument >> inner_dsl_function_def
                )
            output_argument_types = [
                activated_inner_dsl_function_def.active_io_configuration[1]
                for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
            ]
            if not all(
                output_argument_type.is_subtype_of(VoidType())
                for output_argument_type in output_argument_types[:-1]
            ):
                raise IncompatibleCompositionError()
            self.active_io_configuration = (
                input_argument.active_io_configuration[1],
                output_argument_types[-1],
            )
        else:
            self._postpone_method(self.check_composition, input_argument)
