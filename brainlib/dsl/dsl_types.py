import numpy
import pytest
from typing import List, Tuple
import typing


class DSLType:
    def __eq__(self, other):
        return type(self) == type(other)

    def is_subtype_of(self, other):
        return isinstance(self, type(other))


class TupleType(DSLType):
    def __init__(self, *dsl_types):
        self.dsl_types = dsl_types

    def __eq__(self, other):
        return super().__eq__(other) and self.dsl_types == other.dsl_types

    def is_subtype_of(self, other):
        if isinstance(other, type(self)):
            return all(
                i.is_subtype_of(j) for i, j in zip(self.dsl_types, other.dsl_types)
            )
        else:
            return super().is_subtype_of(other)


class ArrayType(DSLType):
    def __init__(self, dsl_type):
        self.dsl_type = dsl_type

    def __eq__(self, other):
        return super().__eq__(other) and self.dsl_type == other.dsl_type

    def is_subtype_of(self, other):
        if isinstance(other, type(self)):
            return self.dsl_type.is_subtype_of(other.dsl_type)
        else:
            return super().is_subtype_of(other)


class IntType(DSLType):
    pass


class FloatType(DSLType):
    pass


class BoolType(DSLType):
    pass


class VoidType(DSLType):
    pass


class VectorType(DSLType):
    pass
