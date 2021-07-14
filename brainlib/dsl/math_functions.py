import numpy
import pytest
from typing import List, Tuple
import typing
from .dsl_function import DSLFunctionDef
from .dsl_types import BoolType, TupleType, IntType, FloatType, DSLType


class Xor(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(TupleType(IntType(), IntType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Not(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(BoolType(), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class LesserThan(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class LesserEquals(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class GreaterThan(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class GreaterEquals(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Equals(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(TupleType(DSLType(), DSLType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class NotEquals(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), BoolType()),
                (TupleType(FloatType(), FloatType()), BoolType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Min(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Max(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (TupleType(IntType(), IntType()), IntType()),
                (TupleType(FloatType(), FloatType()), FloatType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class And(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(TupleType(BoolType(), BoolType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Or(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(TupleType(BoolType(), BoolType()), BoolType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument
