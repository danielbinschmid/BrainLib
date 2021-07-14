from __future__ import annotations
import numpy
import pytest
from typing import List, Tuple
import typing


class VectorRef:
    pass


class VSABase:
    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        raise NotImplementedError

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        raise NotImplementedError

    def import_vector(self, vector: VectorType) -> VectorRef:
        raise NotImplementedError

    def export_vector(self, ref: VectorRef) -> VectorType:
        raise NotImplementedError

    def delete_vector(self, ref: VectorRef):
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
        self.implementation.import_vector(dsl_function_def)

    def export_vector(self, ref: VectorRef) -> VectorType:
        self.implementation.export_vector(dsl_function_def)

    def delete_vector(self, ref: VectorRef):
        self.implementation.delete_vector(dsl_function_def)


class MAPI(VSA):
    pass


class MAPINumpy(VSAImplementation):
    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        self._check_postponed_method_consistency(dsl_function_def)

        def recurse(
            dsl_function_def: DSLFunctionDef, dsl_function=lambda x: x
        ) -> DSLFunction:
            if dsl_function_def.key != None:
                dsl_function_tmp = dsl_function
                key = dsl_function_def.key
                dsl_function = lambda x: dsl_function_tmp(x)[key]
                return recursion_footer(dsl_function_def, dsl_function)
            implementation = {
                "Bundle": lambda x: sum(x),
                "Bind": lambda x: numpy.multiply(*x),
                "Permutate": lambda x: numpy.roll(x, 1),
                "Ident": lambda x: x,
                "ComposeArray": lambda x: [x,],
                "ComposeTuple": lambda x: (x,),
            }
            next_step = implementation[type(dsl_function_def).__name__]
            dsl_function_tmp = dsl_function
            dsl_function = lambda x: dsl_function_tmp(next_step(x))
            return recursion_footer(dsl_function_def, dsl_function)

        def recursion_footer(dsl_function_def, dsl_function):
            if dsl_function_def.input_argument != None:
                return recurse(dsl_function_def.input_argument, dsl_function)
            else:
                return dsl_function

        dsl_function_tmp = recurse(dsl_function_def)
        input_type = self._match_type(
            dsl_function_def.traverse_to_inner().active_io_configuration[0]
        )
        output_type = self._match_type(dsl_function_def.active_io_configuration[1])

        def dsl_function(input_argument: input_type) -> output_type:
            return dsl_function_tmp(input_argument)

        return dsl_function

    def _check_postponed_method_consistency(self, dsl_function_def):
        if dsl_function_def.postponed_methods:
            raise Exception(
                "At least one postponed method was not continued during DSLFunctionDef construction."
            )
        while dsl_function_def.input_argument != None:
            dsl_function_def = dsl_function_def.input_argument

    def _match_type(self, dsl_type: DSLType):
        def compose_tuple():
            tuple_types = [
                self._match_type(tuple_subtype) for tuple_subtype in dsl_type.dsl_types
            ]
            identity = lambda *x: x
            return Tuple[identity(*tuple_types)]

        dsl_types = {
            "IntType": lambda: numpy.intc.__name__,
            "FloatType": lambda: numpy.single.__name__,
            "VectorType": lambda: numpy.ndarray.__name__,
            "ArrayType": lambda: List[self._match_type(dsl_type.dsl_type)],
            "TupleType": compose_tuple,
        }
        type_function = dsl_types[type(dsl_type).__name__]
        return type_function()
