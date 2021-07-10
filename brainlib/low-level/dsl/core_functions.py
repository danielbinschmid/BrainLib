import numpy
import pytest
from typing import List, Tuple
import typing


class ComposeTuple(DSLFunctionDef):
	def __init__(self, *input_argument):
		for i in input_argument:
			if not isinstance(i, DSLFunctionDef):
				raise Exception("DSLFunctionDef input is not a DSLFunctionDef")
		if not input_argument:
			super().__init__([(DSLType(), TupleType(DSLType()))])
			input_argument = None
		else:
			input_argument_types = [
				i.active_io_configuration[1] for i in input_argument
			]
			super().__init__([(DSLType(), TupleType(*input_argument_types))])
			self.active_io_configuration = (
				input_argument_types[0],
				TupleType(*input_argument_types),
			)
			input_argument = input_argument[0]
		self.input_argument = input_argument

	def check_composition(self, *input_argument):
		input_argument_types = [i.active_io_configuration[1] for i in input_argument]
		self.active_io_configuration = (
			input_argument_types[0],
			TupleType(*input_argument_types),
		)


class ComposeArray(DSLFunctionDef):
	def __init__(self, *input_argument):
		if not all(
			isinstance(i, type(input_argument[0].output_type))
			for i.output_type in input_argument
		):
			raise Exception("Array elements should to be of uniform type.")
		super().__init__([(None, ArrayType(input_argument[0]))])
		self.input_argument = input_argument


class Ident(DSLFunctionDef):
	def __init__(self, input_argument: DSLFunctionDef = None):
		if input_argument == None:
			super().__init__([(DSLType(), DSLType())])
		else:
			super().__init__(input_argument.io_configurations)
			self.check_composition(input_argument)
		self.input_argument = input_argument

	def check_composition(self, input_argument):
		if input_argument.active_io_configuration != None:
			self.active_io_configuration = input_argument.active_io_configuration
		else:
			self._postpone_method(self.check_composition, (input_argument,))

	def with_input(self, input_type):
		io_configuration = next(
			(i for i in self.io_configurations if input_type.is_subtype_of(i[0])), None
		)
		if io_configuration != None:
			self.active_io_configuration = (input_type, input_type)
		else:
			raise Exception(
				"Function input type is not compatible with given input type."
			)
		return self


class Seq(DSLFunctionDef):
	pass
	# Input
	# Functions
	# Output of last function
	# Void except for last function


class If(DSLFunctionDef):
	def __init__(self, input_argument: DSLFunctionDef = None):
		super().__init__([(TupleType(BoolType(), DSLType(), DSLType()), DSLType())])
		self.check_composition(input_argument)
		self.input_argument = input_argument
