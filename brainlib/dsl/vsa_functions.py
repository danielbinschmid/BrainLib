import numpy
import pytest
from typing import List, Tuple
import typing
from .dsl_function import DSLFunctionDef
from .dsl_types import ArrayType, IntType, VectorType, TupleType


class Add(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(ArrayType(IntType()), IntType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Bundle(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (ArrayType(VectorType()), VectorType()),
                (TupleType(VectorType(), VectorType()), VectorType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Bind(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__(
            [
                (ArrayType(VectorType()), VectorType()),
                (TupleType(VectorType(), VectorType()), VectorType()),
            ]
        )
        self.check_composition(input_argument)
        self.input_argument = input_argument


class Permutate(DSLFunctionDef):
    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(VectorType(), VectorType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument
