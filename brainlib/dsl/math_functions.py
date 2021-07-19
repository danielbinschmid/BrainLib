import numpy
import pytest
from typing import List, Tuple, Optional
import typing
from .dsl_function import DSLFunctionDef
from .dsl_types import BoolType, TupleType, ArrayType, IntType, FloatType, DSLType


class Add(DSLFunctionDef):
    """Adds two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(ArrayType(FloatType()), FloatType()), (ArrayType(IntType()), IntType())]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Sub(DSLFunctionDef):
    """Subtracts two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(ArrayType(FloatType()), FloatType()), (ArrayType(IntType()), IntType())]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Mul(DSLFunctionDef):
    """Multiplies two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(ArrayType(FloatType()), FloatType()), (ArrayType(IntType()), IntType())]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class TrueDiv(DSLFunctionDef):
    """Division of two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(ArrayType(FloatType()), FloatType()), (ArrayType(IntType()), FloatType())]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class FloorDiv(DSLFunctionDef):
    """Division of two numbers either of FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(ArrayType(FloatType()), FloatType()), (ArrayType(IntType()), IntType())]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class And(DSLFunctionDef):
    """Logial AND of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(TupleType(BoolType(), BoolType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Or(DSLFunctionDef):
    """Logial OR of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(TupleType(BoolType(), BoolType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Xor(DSLFunctionDef):
    """Logial XOR of two BoolType instances."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(TupleType(IntType(), IntType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Not(DSLFunctionDef):
    """Negates BoolType value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(BoolType(), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class LesserThan(DSLFunctionDef):
    """Compares two numbers, returns True if the first value is lesser than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class LesserEquals(DSLFunctionDef):
    """Compares two numbers, returns true if the first value is lesser than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class GreaterThan(DSLFunctionDef):
    """Compares two numbers, returns true if the first value is greater than the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class GreaterEquals(DSLFunctionDef):
    """Compares two numbers, returns true if the first value is greater than or equal to the second value."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Equals(DSLFunctionDef):
    """Compares two DSLTypes for equality.

    Returns:
        True if types are equal otherwise False.
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(TupleType(DSLType(), DSLType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class NotEquals(DSLFunctionDef):
    """Compares two DSLTypes for unequality.

    Returns:
        False if types are equal otherwise True.
    """

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Min(DSLFunctionDef):
    """Returns the minimum of two numbers either FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Max(DSLFunctionDef):
    """Returns the maximum of two numbers either FloatType or IntType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Sqrt(DSLFunctionDef):
    """Calculates square root of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Sin(DSLFunctionDef):
    """Calculates sine of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Cos(DSLFunctionDef):
    """Calculates cosine root of a FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Floor(DSLFunctionDef):
    """Floors a number of type FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Ceil(DSLFunctionDef):
    """Ceils a number of type FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Round(DSLFunctionDef):
    """Rounds a number of type FloatType to the next integer, type stays FloatType."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(FloatType(), FloatType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument
