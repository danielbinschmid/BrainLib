from __future__ import annotations
from typing import TypeVar, Dict, Union, Tuple, Generic
from . import InternalVectorRef
from .vsa_implementation import VSAImplementation
from abc import ABC, abstractmethod
import brainlib.vsa as brainlib_vsa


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

    def __init__(self, config: brainlib_vsa.VSAConfig):
        """Create new VSAImplementation

        Creates a new VSAImplementation with a defined config

        Args:
            config: Defines vector length and other HDC properties
        """

        super().__init__(config)
        self.vectors = {}

    def get_current_vector(
        self, vector_ref: InternalVectorRef
    ) -> Union[TVector, TUnnormalizedVector]:
        """Gets the current data of a vector

        If necessary, loads if from other VSAImplementations

        Args:
            vector_ref: The vector to load

        Returns:
            The loaded vector
        """

        if vector_ref in self.vectors:
            current_counter, vector_data = self.vectors[vector_ref]
            if vector_ref.update_counter == current_counter:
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
        return vector_data

    def set_current_vector(
        self, vector_ref: InternalVectorRef, value: Union[TVector, TUnnormalizedVector]
    ) -> None:
        """Sets the current data of a vector

        Args:
            vector_ref: The vector to set
            value: The value of the vector
        """
        vector_ref.update_counter += 1
        self.vectors[vector_ref] = (vector_ref.update_counter, vector_ref)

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

    def export_vector(
        self, vector_ref: InternalVectorRef
    ) -> Union[TVector, TUnnormalizedVector]:
        if vector_ref.unnormalized:
            return self.internal_to_external_unnormalized_vector(
                self.get_current_vector(vector_ref)
            )
        else:
            return self.internal_to_external_vector(self.get_current_vector(vector_ref))
