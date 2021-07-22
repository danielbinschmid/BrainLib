from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple, Any
import typing


class DSLType:
    """An instance of this class templates a DSL type.

    This is important for type correctness in DSL functions.
    """

    def __eq__(self, other: Any) -> bool:
        return type(self) == type(other)

    def is_subtype_of(self, other: DSLType) -> bool:
        """Checks if a certain DSLType is a subtype of another DSLType.

        Used for compability checks and cases where DSL types are not specified completely.
        """
        return isinstance(self, type(other))


class TupleType(DSLType):
    """Represents a tuple."""

    dsl_types: Tuple[DSLType, ...]
    """The DSL types that a TupleType consists of."""

    def __init__(self, *dsl_types: DSLType):
        self.dsl_types = dsl_types

    def __eq__(self, other: Any) -> bool:
        return super().__eq__(other) and self.dsl_types == other.dsl_types

    def is_subtype_of(self, other: DSLType) -> bool:
        if isinstance(other, type(self)):
            return all(
                dsl_type.is_subtype_of(dsl_subtype)
                for dsl_type, dsl_subtype in zip(self.dsl_types, other.dsl_types)
            )
        else:
            return super().is_subtype_of(other)


class ArrayType(DSLType):
    """Represents a list of variable length."""

    dsl_type: DSLType
    """DSLType of ArrayType elements."""

    def __init__(self, dsl_type: DSLType):
        self.dsl_type = dsl_type

    def __eq__(self, other: Any) -> bool:
        return super().__eq__(other) and self.dsl_type == other.dsl_type

    def is_subtype_of(self, other: DSLType) -> bool:
        if isinstance(other, type(self)):
            return self.dsl_type.is_subtype_of(other.dsl_type)
        else:
            return super().is_subtype_of(other)


class IntType(DSLType):
    """Represents an integer."""

    pass


class FloatType(DSLType):
    """Represents a floating point number."""

    pass


class BoolType(DSLType):
    """Represents a boolean value."""

    pass


class VoidType(DSLType):
    """Represents a None type."""

    pass


class VectorType(DSLType):
    """Represents a vector with elements of for example IntType, FloatType or BoolType."""

    pass


class UVectorType(DSLType):
    """Represents an unnormalized vector with elements of for example IntType, FloatType or BoolType."""

    pass
