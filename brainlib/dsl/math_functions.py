from typing import Optional, List
from math import sqrt, sin, cos, floor, ceil
from .core_functions import DSLCoreFunctionDef
from .dsl_function import DSLFunctionDef, DSLFunction
from .dsl_types import BoolType, TupleType, ArrayType, IntType, FloatType, DSLType


class Add(DSLCoreFunctionDef):
    """Adds two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (ArrayType(FloatType()), FloatType()),
                (ArrayType(IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
                (TupleType(IntType(), IntType()), IntType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(sum(x))


class Sub(DSLCoreFunctionDef):
    """Subtracts two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (ArrayType(FloatType()), FloatType()),
                (ArrayType(IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
                (TupleType(IntType(), IntType()), IntType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] - sum(x[1:]))


class Mul(DSLCoreFunctionDef):
    """Multiplies two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (ArrayType(FloatType()), FloatType()),
                (ArrayType(IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
                (TupleType(IntType(), IntType()), IntType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] * x[1])


class TrueDiv(DSLCoreFunctionDef):
    """Division of two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (ArrayType(FloatType()), FloatType()),
                (ArrayType(IntType()), FloatType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
                (TupleType(IntType(), IntType()), FloatType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] / x[1])


class FloorDiv(DSLCoreFunctionDef):
    """Division of two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (ArrayType(FloatType()), FloatType()),
                (ArrayType(IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
                (TupleType(IntType(), IntType()), IntType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(floor(x[0] / x[1]))


class And(DSLCoreFunctionDef):
    """Logial AND of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(TupleType(BoolType(), BoolType()), BoolType())], input_argument
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(all(x))


class Or(DSLCoreFunctionDef):
    """Logial OR of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(TupleType(BoolType(), BoolType()), BoolType())], input_argument
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(any(x))


class Xor(DSLCoreFunctionDef):
    """Logial XOR of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(TupleType(BoolType(), BoolType()), BoolType())], input_argument
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] ^ x[1])


class Not(DSLCoreFunctionDef):
    """Negates BoolType value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(BoolType(), BoolType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(not x)


class LesserThan(DSLCoreFunctionDef):
    """Compares two numbers, returns True if the first value is lesser than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] < x[1])


class LesserEquals(DSLCoreFunctionDef):
    """Compares two numbers, returns true if the first value is lesser than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] <= x[1])


class GreaterThan(DSLCoreFunctionDef):
    """Compares two numbers, returns true if the first value is greater than the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] > x[1])


class GreaterEquals(DSLCoreFunctionDef):
    """Compares two numbers, returns true if the first value is greater than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] >= x[1])


class Equals(DSLCoreFunctionDef):
    """Compares two DSLTypes for equality.

    Returns:
        True if types are equal otherwise False.
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(TupleType(DSLType(), DSLType()), BoolType())], input_argument
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] == x[1])


class NotEquals(DSLCoreFunctionDef):
    """Compares two DSLTypes for unequality.

    Returns:
        False if types are equal otherwise True.
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(x[0] != x[1])


class Min(DSLCoreFunctionDef):
    """Returns the minimum of two numbers either FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(min(x))


class Max(DSLCoreFunctionDef):
    """Returns the maximum of two numbers either FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(max(x))


class Sqrt(DSLCoreFunctionDef):
    """Calculates square root of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(sqrt(x))


class Sin(DSLCoreFunctionDef):
    """Calculates sine of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(sin(x))


class Cos(DSLCoreFunctionDef):
    """Calculates cosine root of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(cos(x))


class Floor(DSLCoreFunctionDef):
    """Floors a number of type FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(floor(x))


class Ceil(DSLCoreFunctionDef):
    """Ceils a number of type FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(ceil(x))


class Round(DSLCoreFunctionDef):
    """Rounds a number of type FloatType to the next integer, type stays FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())], input_argument)
        self.check_composition(input_argument)

    def compile(
        self,
        dsl_function: DSLFunction,
        inner_dsl_functions: Optional[List[DSLFunction]] = None,
    ) -> DSLFunction:
        return lambda x: dsl_function(round(x))
