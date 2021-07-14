import numpy
import pytest
from typing import List, Tuple
import typing
from .dsl_function import DSLFunctionDef
from .dsl_types import DSLType


class ComposeTuple(DSLFunctionDef):
    """Constructed with a list of functions, all functions must be compatible with the same input."""

    def __init__(self, *input_argument):
        """
		Args:
			*input_argument: Variable length of DSLFunctionDef instances.
		"""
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
    """Similar to ComposeTuple, however returns an array instead of a tuple, all functions must be compatible with the same input and have the same output."""

    def __init__(self, *input_argument):
        """
		Args:
			*input_argument: Variable length of DSLFunctionDef instances.
		"""
        if not all(
            isinstance(i, type(input_argument[0].output_type))
            for i.output_type in input_argument
        ):
            raise Exception("Array elements should to be of uniform type.")
        super().__init__([(None, ArrayType(input_argument[0]))])
        self.input_argument = input_argument


class Ident(DSLFunctionDef):
    """Identity function.

	The `active_io_configuration` is defined by `input_argument`.
	Behaviour: returns the input value.

	Note:
		most likely used in combination with Permutate.
	"""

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

    def with_input(self, input_type: DSLType):
        """Used as header for DSLFunctionDef, to define which input type should be checked during construction.

		Args:
			input_type (DSLType)

		Returns:
			self
		"""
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
    """Sequentially executes several statements on the same input data.

	All but the last subfunction should have the output type `VoidType`, if not they are wrapped in a Permutate which returns nothing.
	Behaviour: calls all functions in order on the input value, retuns the result of the last function.
	"""

    def __init__(self, input_argument: DSLFunctionDef = None):
        """
		Args:
			input_argument (DSLFunctionDef): Is used as input for all subfunctions.
		"""
        pass


class If(DSLFunctionDef):
    """Input is piped into condition, if true the original input is piped into if_function, otherwise piped into else_function.
	
	Input type of condition, if_function and else_function have to be compatible.
	Output type of if_function and else_function have to be compatible.
	Default value vor else_function is Ident().
	condition must have bool as output type.
	"""

    def __init__(self, input_argument: DSLFunctionDef = None):
        super().__init__([(TupleType(BoolType(), DSLType(), DSLType()), DSLType())])
        self.check_composition(input_argument)
        self.input_argument = input_argument
