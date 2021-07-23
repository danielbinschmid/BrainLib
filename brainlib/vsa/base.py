from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple
import typing
from ..dsl.dsl_function import DSLFunctionDef, DSLFunction
from ..dsl.dsl_types import VectorType


class VectorRef:
    pass


class VSABase:
    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        raise NotImplementedError

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        raise NotImplementedError

    def import_vector(self, vector: VectorType) -> VectorRef:
        raise NotImplementedError

    def export_vector(self, vector_ref: VectorRef) -> VectorType:
        raise NotImplementedError

    def delete_vector(self, vector_ref: VectorRef):
        raise NotImplementedError


class VSAImplementation(VSABase):
    def __init__(self, config=None):
        self.config = config


class VSA(VSABase):
    def __init__(self, implementation: VSAImplementation, config=None, data=None):
        self.implementation = implementation
        self.config = config
        self.data = data

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        return self.implementation.compile(dsl_function_def)

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        self.implementation.supports_function(dsl_function_def)

    def import_vector(self, vector: VectorType) -> VectorRef:
        self.implementation.import_vector(vector)

    def export_vector(self, vector_ref: VectorRef) -> VectorType:
        self.implementation.export_vector(vector_ref)

    def delete_vector(self, vector_ref: VectorRef):
        self.implementation.delete_vector(vector_ref)
