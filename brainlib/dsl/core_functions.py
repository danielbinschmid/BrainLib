from __future__ import annotations
from typing import List, Tuple, Optional, Union, Any, Iterable
from abc import abstractmethod
from collections.abc import Callable
from .dsl_function import (
    DSLFunctionDef,
    DSLFunction,
    IncompatibleFunctionInputError,
    IncompatibleCompositionError,
)
from .dsl_types import DSLType, TupleType, ArrayType, BoolType, VoidType
from ..vsa import InternalVectorRef

PythonDSLType = Union[
    None,
    int,
    float,
    bool,
    InternalVectorRef,
    List["PythonDSLType"],
    Tuple["PythonDSLType", ...],
]


class DSLCoreFunctionDef(DSLFunctionDef):
    """Basically a DSLFunctionDef with an additional default implementation.

    This is possible due to its independency from VSA specific part.
    """

    @abstractmethod
    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        """The default implementation of the associated core function.

        Args:
            dsl_function: Given DSLFunction to compose the compiled function with.

            dsl_function_def: The DSLFunctionDef to compile.

            inner_dsl_functions: Tuple of lambdas given for inner DSLFunction impementation usage.

        Returns:
            The executable function.
        """


class ComposeTuple(DSLCoreFunctionDef):
    """Constructed with a list of functions, all functions must be compatible with the same input.

    Behavior:
        Pipes the input into all subfunctions, creates a tuple of all results.
    """

    def __init__(
        self,
        *inner_dsl_function_defs: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Sets input_argument as self.input_argument.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: Optional DSLFunctions as templates for tuple composition.
        """
        if input_argument is None:
            super().__init__(
                [(DSLType(), TupleType(DSLType()))],
                inner_dsl_function_defs=list(inner_dsl_function_defs),
            )
        else:
            output_argument_types = [
                DSLType() for inner_dsl_function_def in inner_dsl_function_defs
            ]
            super().__init__(
                [(DSLType(), TupleType(*output_argument_types))],
                input_argument,
                list(inner_dsl_function_defs),
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                activated_inner_dsl_function_defs = []
                assert self.inner_dsl_function_defs is not None
                for inner_dsl_function_def in self.inner_dsl_function_defs:
                    activated_inner_dsl_function_defs.append(
                        input_argument >> inner_dsl_function_def
                    )
                assert None not in activated_inner_dsl_function_defs
                output_argument_types = [
                    activated_inner_dsl_function_def.active_io_configuration[1]
                    for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
                    if activated_inner_dsl_function_def.active_io_configuration
                    is not None
                ]
                self.active_io_configuration = (
                    input_argument.active_io_configuration[1],
                    TupleType(*output_argument_types),
                )
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is None:
            inner_dsl_functions = [lambda x: x]

        def dsl_function_tmp(input_argument: Any) -> Any:
            assert inner_dsl_functions is not None
            return dsl_function(
                (
                    *[
                        inner_dsl_function(input_argument)
                        for inner_dsl_function in inner_dsl_functions
                    ],
                )
            )

        return dsl_function_tmp


class ComposeArray(DSLCoreFunctionDef):
    """Similar to ComposeTuple, however returns an array instead of a tuple.

    All functions must be compatible with the same input and have the same output.
    """

    def __init__(
        self,
        *inner_dsl_function_defs: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Sets input_argument as self.input_argument.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: Optional DSLFunctions as templates for tuple composition.
        """
        if input_argument is None:
            super().__init__(
                [(DSLType(), ArrayType(DSLType()))],
                inner_dsl_function_defs=list(inner_dsl_function_defs),
            )
        else:
            super().__init__(
                [(DSLType(), ArrayType(DSLType()))],
                input_argument,
                list(inner_dsl_function_defs),
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        """Additionally checks if all input arguments have the same output_type.

        Args:
            input_argument: DSLFunctionDef that is checked type safety upon.
        """
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                activated_inner_dsl_function_defs = []
                assert self.inner_dsl_function_defs is not None
                for inner_dsl_function_def in self.inner_dsl_function_defs:
                    activated_inner_dsl_function_defs.append(
                        input_argument >> inner_dsl_function_def
                    )
                output_argument_types = [
                    activated_inner_dsl_function_def.active_io_configuration[1]
                    for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
                    if activated_inner_dsl_function_def.active_io_configuration
                    is not None
                ]
                if not all(
                    output_argument_type.is_subtype_of(output_argument_types[0])
                    for output_argument_type in output_argument_types
                ):
                    raise UniformElementError()
                assert input_argument.active_io_configuration is not None
                self.active_io_configuration = (
                    input_argument.active_io_configuration[1],
                    TupleType(*output_argument_types),
                )
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is None:
            inner_dsl_functions = [lambda x: x]

        def dsl_function_tmp(input_argument: Any) -> Any:
            assert inner_dsl_functions is not None
            return dsl_function(
                [
                    inner_dsl_function(input_argument)
                    for inner_dsl_function in inner_dsl_functions
                ]
            )

        return dsl_function_tmp


class UniformElementError(ValueError):
    """Array/If elements should to be of uniform DSLType."""


class Const(DSLCoreFunctionDef):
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

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is not None:
            raise InnerDSLFunctionNotSupportedError()
        return lambda x: dsl_function(self.value)


class InnerDSLFunctionNotSupportedError(Exception):
    """Inner DSL functions cannot be used by this DSLFunction implementation."""


class PythonFunction(DSLCoreFunctionDef):
    """Can be used to evaluate a Python expression.

    Never handeled by the VSAImplementation.
    Input and output types depend on the provided Python functions and have to be specified.

    Behavior:
        Pipes the input into the provided function, and returns the result.

    Note:
        This should only be used if absolutely necessary, as it has a performance impact.
    """

    python_function: Callable[..., PythonDSLType]
    """Applied Python function."""

    io_configuration: Tuple[DSLType, DSLType]
    """Expected input and output type of Python function."""

    def __init__(
        self,
        python_function: Callable[..., PythonDSLType],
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

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is not None:
            raise InnerDSLFunctionNotSupportedError()
        return lambda x: dsl_function(self.python_function(x))


class Ident(DSLCoreFunctionDef):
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
        if input_argument is not None:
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

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is not None:
            raise InnerDSLFunctionNotSupportedError()
        return dsl_function


class Perm(DSLCoreFunctionDef):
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

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                output_type: DSLType
                if isinstance(input_argument.active_io_configuration[1], TupleType):
                    assert isinstance(
                        input_argument.active_io_configuration[1], TupleType
                    )
                    for key in self.permutation:
                        if key < 0 or key >= len(
                            input_argument.active_io_configuration[1].dsl_types
                        ):
                            raise IndexError("Index out of bounds.")
                    if len(self.permutation) == 0:
                        output_type = VoidType()
                    if len(self.permutation) == 1:
                        output_type = input_argument.active_io_configuration[
                            1
                        ].dsl_types[key]
                    else:
                        output_type = TupleType(
                            *(
                                input_argument.active_io_configuration[1].dsl_types[key]
                                for key in self.permutation
                            )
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

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is not None:
            raise InnerDSLFunctionNotSupportedError()
        if len(self.permutation) == 0:
            return lambda x: None
        elif len(self.permutation) == 1:
            return lambda x: dsl_function(x[self.permutation[0]])
        else:
            l = lambda x: dsl_function((*[x[key] for key in self.permutation],))
            return l


class SingularTypeError(ValueError):
    """Operation cannot be applied on singular type. It must support one or more of the following types: TupleType, ArrayType"""


class Foreach(DSLCoreFunctionDef):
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
        map_function: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
        parallel: bool = False,
    ):
        """`function` output type is used to set."""
        if input_argument is None:
            super().__init__(
                [(ArrayType(DSLType()), DSLType())],
                inner_dsl_function_defs=[map_function],
            )
        else:
            super().__init__(
                [(ArrayType(DSLType()), DSLType())],
                input_argument,
                [map_function],
            )
            self.check_composition(input_argument)

        self.parallel = parallel

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                if isinstance(input_argument.active_io_configuration[1], ArrayType):
                    input_type = input_argument.active_io_configuration[1].dsl_type
                    assert self.inner_dsl_function_defs is not None
                    dsl_function_def = (
                        Ident().with_input(input_type)
                        >> self.inner_dsl_function_defs[0]
                    )
                    output_type: DSLType
                    assert dsl_function_def.active_io_configuration is not None
                    if dsl_function_def.active_io_configuration[1].is_subtype_of(
                        VoidType()
                    ):
                        output_type = VoidType()
                    else:
                        output_type = ArrayType(
                            dsl_function_def.active_io_configuration[1]
                        )
                    self.active_io_configuration = (input_type, output_type)
                elif isinstance(input_argument.active_io_configuration[1], TupleType):
                    raise ValueError(
                        "Tuples are not supported. Please use 'ArrayType' as input."
                    )
                else:
                    raise SingularTypeError()
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is None:
            inner_dsl_functions = [lambda x: x]
        inner_dsl_function = inner_dsl_functions[0]

        def dsl_function_tmp(input_argument: Iterable) -> Any:
            results = []
            for element in input_argument:
                result = inner_dsl_function(element)
                if result is not None:
                    results.append(result)
            if len(results) == 0:
                return None
            return dsl_function(results)

        return dsl_function_tmp


class InnerDSLFunctionsLengthError(ValueError):
    """Length of given inner DSLFunctions is not compatible."""


class If(DSLCoreFunctionDef):
    """Input is piped into condition, if true the original input is piped into if_function, otherwise piped into else_function.

    Input type of condition, if_function and else_function have to be compatible.
    Output type of if_function and else_function have to be compatible.
    """

    def __init__(
        self,
        condition_function: Callable,
        if_function: DSLFunctionDef,
        else_function: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        super().__init__(
            [(TupleType(BoolType(), DSLType()), DSLType()), (BoolType(), DSLType())],
            input_argument,
            [condition_function, if_function, else_function],
        )
        self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        """Additionally checks if all input arguments have the same output_type.

        Args:
            input_argument: DSLFunctionDef that is checked type safety upon.
        """
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                activated_inner_dsl_function_defs = []
                assert self.inner_dsl_function_defs is not None
                for inner_dsl_function_def in self.inner_dsl_function_defs:
                    activated_inner_dsl_function_defs.append(
                        input_argument >> inner_dsl_function_def
                    )
                output_argument_types = [
                    activated_inner_dsl_function_def.active_io_configuration[1]
                    for activated_inner_dsl_function_def in activated_inner_dsl_function_defs[
                        1:
                    ]
                    if activated_inner_dsl_function_def.active_io_configuration
                    is not None
                ]
                if (
                    not activated_inner_dsl_function_defs[0]
                    .active_io_configuration[1]
                    .is_subtype_of(BoolType())
                ):
                    raise MustReturnBoolError(
                        "The condition function must return a bool"
                    )
                if not all(
                    output_argument_type.is_subtype_of(output_argument_types[0])
                    for output_argument_type in output_argument_types
                ):
                    raise UniformElementError()
                assert input_argument.active_io_configuration is not None
                self.active_io_configuration = (
                    input_argument.active_io_configuration[1],
                    TupleType(*output_argument_types),
                )
            else:
                self._postpone_method(self.check_composition, (input_argument,))

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        assert inner_dsl_functions is not None and len(inner_dsl_functions) == 3

        def dsl_function_tmp(input_argument: Any) -> Any:
            if inner_dsl_functions[0](input_argument):
                return dsl_function(inner_dsl_functions[1](input_argument))
            else:
                return dsl_function(inner_dsl_functions[2](input_argument))

        return dsl_function_tmp


class MustReturnBoolError(Exception):
    """Raised if the condition function of If does not return a bool"""


class Seq(DSLCoreFunctionDef):
    """Sequentially executes several statements on the same input data.

    All but the last subfunction should have the output type VoidType, if not they are wrapped in a Permutate which returns nothing.

    Behavior:
        Calls all functions in order on the input value, returns the result of the last function.
    """

    def __init__(
        self,
        *inner_dsl_function_defs: DSLFunctionDef,
        input_argument: Optional[DSLFunctionDef] = None,
    ):
        """Sets input_argument as self.input_argument and all inner_dsl_function_defs.

        Initializes known io_configurations.

        Args:
            input_argument: Variable length of DSLFunctionDef instances.
            inner_dsl_function_defs: DSLFunctions as templates for sequential execution.
        """
        inner_dsl_function_defs_noreturn = [
            function_def[None] for function_def in inner_dsl_function_defs[:-1]
        ] + [inner_dsl_function_defs[-1]]
        self.inner_dsl_function_defs = inner_dsl_function_defs_noreturn
        if input_argument is None:
            super().__init__(
                [(DSLType(), DSLType())],
                inner_dsl_function_defs=inner_dsl_function_defs_noreturn,
            )
        else:
            super().__init__(
                [(DSLType(), DSLType())],
                input_argument,
                inner_dsl_function_defs_noreturn,
            )
            self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]) -> None:
        if input_argument is not None:
            if input_argument.active_io_configuration is not None:
                activated_inner_dsl_function_defs = []
                assert self.inner_dsl_function_defs is not None
                for inner_dsl_function_def in self.inner_dsl_function_defs:
                    activated_inner_dsl_function_defs.append(
                        input_argument >> inner_dsl_function_def
                    )
                output_argument_types = [
                    activated_inner_dsl_function_def.active_io_configuration[1]
                    for activated_inner_dsl_function_def in activated_inner_dsl_function_defs
                    if activated_inner_dsl_function_def.active_io_configuration
                    is not None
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
                self._postpone_method(self.check_composition, (input_argument,))

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        if inner_dsl_functions is None:
            inner_dsl_functions = [lambda x: x]

        def dsl_function_tmp(input_argument: Any) -> Any:
            assert inner_dsl_functions is not None
            for dsl_function_element in inner_dsl_functions[:-1]:
                dsl_function_element(input_argument)
            return inner_dsl_functions[-1](input_argument)

        return dsl_function_tmp
