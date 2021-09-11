from __future__ import annotations
from typing import TypeVar, Dict, Union, Tuple, Generic, Callable, Type, Iterable
from . import InternalVectorRef
from .vsa_implementation import VSAImplementation
from abc import ABC, abstractmethod
import brainlib.vsa as brainlib_vsa
from ..dsl import DSLFunctionDef, DSLFunction

TVector = TypeVar("TVector")
TUnnormalizedVector = TypeVar("TUnnormalizedVector")
TVectorImplementation = TypeVar("TVectorImplementation")
TUnnormalizedVectorImplementation = TypeVar("TUnnormalizedVectorImplementation")


class VSAPythonImplementation(
    VSAImplementation[TVector, TUnnormalizedVector],
    ABC,
    Generic[
        TVector,
        TUnnormalizedVector,
        TVectorImplementation,
        TUnnormalizedVectorImplementation,
    ],
):
    """Placeholder for VSA Python implementation specific features."""

    vectors: Dict[InternalVectorRef, Tuple[int, Union[TVector, TUnnormalizedVector]]]
    """Dict with all Vectors this VSAImplementation knows"""

    implementations: Dict[
        Type[DSLFunctionDef], Callable[[DSLFunction, DSLFunctionDef], DSLFunction]
    ]
    """Dict with compile functions for various DSLFunctionDef
    New compile functions can be added here
    """

    def __init__(self, config: brainlib_vsa.VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        super().__init__(config)
        self.vectors = {}
        self.implementations = {}

    @property
    def supported_atomic_dsl_function_def_types(self) -> Iterable[Type[DSLFunctionDef]]:
        return self.implementations.keys()

    def get_current_vector(
        self, vector_ref: Union[InternalVectorRef, Tuple[InternalVectorRef, int]]
    ) -> Union[
        TVector,
        Tuple[TVector, int],
        TUnnormalizedVector,
        Tuple[TUnnormalizedVector, int],
    ]:
        """Gets the current data of a vector

        If necessary, loads if from other VSAImplementations

        Args:
            vector_ref: The vector to load

        Returns:
            The loaded vector
        """

        raw_vector_ref = vector_ref
        if isinstance(raw_vector_ref, tuple):
            (vector_ref, normalization_count) = vector_ref
        if vector_ref in self.vectors:
            current_counter, vector_data = self.vectors[vector_ref]
            if vector_ref.update_counter == current_counter:
                if isinstance(raw_vector_ref, tuple):
                    vector_data = (vector_data, normalization_count)
                return vector_data
        if vector_ref.unnormalized:
            vector_data = self.external_to_internal_unnormalized_vector(
                vector_ref.owning_implementation.export_vector(vector_ref)
            )
        else:
            vector_data = self.external_to_internal_vector(
                vector_ref.owning_implementation.export_vector(vector_ref)
            )
        self.vectors[vector_ref] = (vector_ref.update_counter, vector_data)
        if isinstance(raw_vector_ref, tuple):
            vector_data = (vector_data, normalization_count)
        return vector_data

    def set_current_vector(
        self,
        vector_ref: Union[InternalVectorRef, Tuple[InternalVectorRef, int]],
        value: Union[TVector, TUnnormalizedVector],
    ) -> None:
        """Sets the current data of a vector

        Args:
            vector_ref: The vector to set
            value: The value of the vector
        """

        if isinstance(vector_ref, tuple):
            (vector_ref, _) = vector_ref
        vector_ref.update_counter += 1
        self.vectors[vector_ref] = (vector_ref.update_counter, value)

    @abstractmethod
    def internal_to_external_vector(self, vector: TVectorImplementation) -> TVector:
        """Converts the internal representation of a vector to the external representation

        Args:
            vector: The internal vector to convert

        Returns:
            The converted vector
        """

    @abstractmethod
    def internal_to_external_unnormalized_vector(
        self, vector: TUnnormalizedVectorImplementation
    ) -> TUnnormalizedVector:
        """Converts the internal representation of an unnormalized vector to the external representation

        Args:
            vector: The internal unnormalized vector to convert

        Returns:
            The converted unnormalized vector
        """

    @abstractmethod
    def external_to_internal_vector(self, vector: TVector) -> TVectorImplementation:
        """Converts the external representation of a vector to the internal representation

        Args:
            vector: The external vector to convert

        Returns:
            The converted vector
        """

    @abstractmethod
    def external_to_internal_unnormalized_vector(
        self, vector: TUnnormalizedVector
    ) -> TUnnormalizedVectorImplementation:
        """Converts the external representation of an unnormalized vector to the internal representation

        Args:
            vector: The external unnormalized vector to convert

        Returns:
            The converted unnormalized vector
        """

    def import_vector(self, vector: TVector) -> InternalVectorRef:
        new_vector_ref = self.next_vector_ref(False)
        self.set_current_vector(
            new_vector_ref, self.external_to_internal_vector(vector)
        )
        return new_vector_ref

    def import_unnormalized_vector(
        self, vector: TUnnormalizedVector
    ) -> InternalVectorRef:
        new_vector_ref = self.next_vector_ref(True)
        self.set_current_vector(
            new_vector_ref, self.external_to_internal_unnormalized_vector(vector)
        )
        return new_vector_ref

    def delete_vector(self, vector_ref: InternalVectorRef) -> None:
        self.vectors.pop(vector_ref, None)

    def export_vector(
        self, vector_ref: InternalVectorRef
    ) -> Union[TVector, TUnnormalizedVector]:
        if vector_ref.unnormalized:
            return self.internal_to_external_unnormalized_vector(
                self.get_current_vector(vector_ref)
            )
        else:
            return self.internal_to_external_vector(self.get_current_vector(vector_ref))

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        """
        Args:
            dsl_function_def: The DSLFunctionDef that is transformed into an executable function

        Raises:
            DoubleBranchingError
        """
        self._check_postponed_method_consistency(dsl_function_def)

        dsl_function = lambda x: x
        while True:
            implementation = self.implementations[type(dsl_function_def)]
            dsl_function = implementation(dsl_function, dsl_function_def)
            if dsl_function_def.input_argument is not None:
                dsl_function_def = dsl_function_def.input_argument
            else:
                break

        return dsl_function

    @staticmethod
    def _check_postponed_method_consistency(dsl_function_def):
        if dsl_function_def.postponed_methods:
            raise Exception(
                "At least one postponed method was not continued during DSLFunctionDef construction.",
                dsl_function_def,
                dsl_function_def.postponed_methods,
            )
        while dsl_function_def.input_argument is not None:
            dsl_function_def = dsl_function_def.input_argument
