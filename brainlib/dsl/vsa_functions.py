from typing import Optional, Union
from .dsl_function import DSLFunctionDef
from .dsl_types import (
    ArrayType,
    IntType,
    VectorType,
    UVectorType,
    TupleType,
    VoidType,
    FloatType,
)


class Bind(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Binds an array of vectors and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - Vector[]
         - UVector
         - Binds an array of vectors, creates a new vector if new_vector
       * - normalize=true
         - UVector[]
         - Vector
         - Binds an array of unnormalized vectors and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - UVector[]
         - UVector
         - Binds an array of unnormalized vectors, creates a new vector if new_vector
    """

    normalize: bool
    """Flag to specify if the output vector is normalized."""
    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        normalize=False,
        new_vector=False,
    ):
        self.normalize = normalize
        self.new_vector = new_vector
        output_type: Union[VectorType, UVectorType]
        if normalize:
            output_type = VectorType()
        else:
            output_type = UVectorType()
        super().__init__(
            [
                (ArrayType(VectorType()), output_type),
                (TupleType(VectorType(), VectorType()), output_type),
                (ArrayType(UVectorType()), output_type),
                (TupleType(UVectorType(), UVectorType()), output_type),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Bundle(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Bundles an array of vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - Vector[]
         - UVector
         - Bundles an array of vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - UVector[]
         - Vector
         - Bundles an array of unnormalized vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - UVector
         - Bundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (UVector[], Vector[])
         - Vector
         - Bundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - UVector
         - Bundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - Vector
         - Bundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - (Vector, float)[]
         - UVector
         - Bundles an array of vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true
         - (UVector, float)[]
         - Vector
         - Bundles an array of unnormalized vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - (UVector, float)[]
         - UVector
         - Bundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true
         - ((UVector, float)[], (Vector, float)[])
         - Vector
         - Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - UVector
         - Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs, creates a new vector if new_vector
    """

    normalize: bool
    """Flag to specify if the output vector is normalized."""
    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        normalize=False,
        new_vector=False,
    ):
        self.normalize = normalize
        self.new_vector = new_vector
        output_type: Union[VectorType, UVectorType]
        if normalize:
            output_type = VectorType()
        else:
            output_type = UVectorType()
        super().__init__(
            [
                (ArrayType(VectorType()), output_type),
                (TupleType(VectorType(), VectorType()), output_type),
                (ArrayType(UVectorType()), output_type),
                (TupleType(UVectorType(), UVectorType()), output_type),
                (TupleType(UVectorType(), VectorType()), output_type),
                (TupleType(VectorType(), FloatType()), output_type),
                (TupleType(UVectorType(), FloatType()), output_type),
                (
                    TupleType(
                        ArrayType(TupleType(UVectorType(), FloatType())),
                        ArrayType(TupleType(VectorType(), FloatType())),
                    ),
                    output_type,
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Permutate(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Input
         - Output
         - Description
       * - Vector
         - Vector
         - Permutates a vector with the specified permutation one time, creates a new vector if new_vector
       * - UVector
         - UVector
         - Permutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
       * - (Vector, int)
         - Vector
         - Permutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
       * - (UVector, int)
         - UVector
         - Permutates an unnormalized vector with the specified permutation a permutation the given amount of times, creates a new vector if new_vector
    """

    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self, input_argument: Optional[DSLFunctionDef] = None, new_vector=False
    ):
        self.new_vector = new_vector
        super().__init__(
            [
                (VectorType(), VectorType()),
                (UVectorType(), UVectorType()),
                (TupleType(VectorType(), IntType()), VectorType()),
                (TupleType(UVectorType(), IntType()), UVectorType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Unbind(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Unbinds all except the first vector from the first vector and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - Vector[]
         - UVector
         - Unbinds all except the first vector from the first vector, createa a new vector if new_vector
       * - normalize=true
         - UVector[]
         - Vector
         - Unbinds all except the first vector from the first vector (all unnormalized) and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - UVector[]
         - UVector
         - Unbinds all except the first vector from the first vector (all unnormalized), creates a new vector if new_vector
    """

    normalize: bool
    """Flag to specify if the output vector is normalized."""
    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        normalize=False,
        new_vector=False,
    ):
        self.normalize = normalize
        self.new_vector = new_vector
        output_type: Union[VectorType, UVectorType]
        if normalize:
            output_type = VectorType()
        else:
            output_type = UVectorType()
        super().__init__(
            [
                (ArrayType(VectorType()), output_type),
                (TupleType(VectorType(), VectorType()), output_type),
                (ArrayType(UVectorType()), output_type),
                (TupleType(UVectorType(), UVectorType()), output_type),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Unbundle(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Unbundle all except the first vector from the first vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - Vector[]
         - UVector
         - Unbundle all except the first vector from the first vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - UVector[]
         - Vector
         - Unbundle all except the first vector from the first vector (all unnormalized) and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - UVector
         - Unbundle all except the first vector from the first vector (all unnormalized), creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (UVector[], Vector[])
         - Vector
         - Unbundle all normalized vectors and all except the first unnormalized vectors from the first unnormalized vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - UVector
         - Unbundle all normalized vectors and all except the first unnormalized vectors from the first unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - Vector
         - Unbundle all except the first vector-weighting-pairs from the first one and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - (Vector, float)[]
         - UVector
         - Unbundle all except the first vector-weighting-pairs from the first one, creates a new vector if new_vector
       * - normalize=true
         - (UVector, float)[]
         - Vector
         - Unbundle all except the first unnormalized vector-weighting-pairs from the first one and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - (UVector, float)[]
         - UVector
         - Unbundle all except the first unnormalized vector-weighting-pairs from the first one, creates a new vector if new_vector
       * - normalize=true
         - ((UVector, float)[], (Vector, float)[])
         - Vector
         - Unbundle all normalized vector-weighting-paris and all except the first unnormalized vector-weighting-paris from the first one and normalizes the result, creates a new vector if new_vector
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - UVector
         - Unbundle all normalized vector-weighting-paris and all except the first unnormalized vector-weighting-paris from the first one, creates a new vector if new_vector
    """

    normalize: bool
    """Flag to specify if the output vector is normalized."""
    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self,
        input_argument: Optional[DSLFunctionDef] = None,
        normalize=False,
        new_vector=False,
    ):
        self.normalize = normalize
        self.new_vector = new_vector
        output_type: Union[VectorType, UVectorType]
        if normalize:
            output_type = VectorType()
        else:
            output_type = UVectorType()
        super().__init__(
            [
                (ArrayType(VectorType()), output_type),
                (TupleType(VectorType(), VectorType()), output_type),
                (ArrayType(UVectorType()), output_type),
                (TupleType(UVectorType(), UVectorType()), output_type),
                (TupleType(UVectorType(), VectorType()), output_type),
                (TupleType(VectorType(), FloatType()), output_type),
                (TupleType(UVectorType(), FloatType()), output_type),
                (
                    TupleType(
                        ArrayType(TupleType(UVectorType(), FloatType())),
                        ArrayType(TupleType(VectorType(), FloatType())),
                    ),
                    output_type,
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Unpermutate(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Input
         - Output
         - Description
       * - Vector
         - Vector
         - Unpermutates a vector with the specified permutation one time, creates a new vector if new_vector
       * - UVector
         - UVector
         - Unpermutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
       * - (Vector, int)
         - Vector
         - Unpermutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
       * - (UVector, int)
         - UVector
         - Unpermutates an unnormalized vector with the specified permutation a permutation the given amount of times, creates a new vector if new_vector
    """

    new_vector: bool
    """Flag to manage initialization of new memory versus overwriting an existing vector."""

    def __init__(
        self, input_argument: Optional[DSLFunctionDef] = None, new_vector=False
    ):
        self.new_vector = new_vector
        super().__init__(
            [
                (VectorType(), VectorType()),
                (UVectorType(), UVectorType()),
                (TupleType(VectorType(), IntType()), VectorType()),
                (TupleType(UVectorType(), IntType()), UVectorType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Normalize(DSLFunctionDef):
    """Normalizes a vector, creates a new vector if new_vector."""

    def __init__(
        self, input_argument: Optional[DSLFunctionDef] = None, new_vector=False
    ):
        super().__init__(
            [(VectorType(), VectorType()), (UVectorType(), VectorType())],
            input_argument,
        )
        self.check_composition(input_argument)


class CalcSimilarity(DSLFunctionDef):
    """Calculates the similarity between two vectors, returns a normalized similarity (0 if orthogonal, 1 if identical, -1 if inverse)."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (TupleType(VectorType(), VectorType()), FloatType()),
                (TupleType(UVectorType(), UVectorType()), FloatType()),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class RandomVector(DSLFunctionDef):
    """Creates a new random normalized vector."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(VoidType(), VectorType())], input_argument)
        self.check_composition(input_argument)

    def check_composition(self, input_argument):
        """
        Raises:
            Exception: Input needs to be specified for RandomVector.
        """
        if input_argument is not None:
            raise ValueError("Random vector can not be created using any input.")


class SetVector(DSLFunctionDef):
    """Sets second vector to the value of the first vector argument, returns both vectors."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (
                    TupleType(VectorType(), VectorType()),
                    TupleType(VectorType(), VectorType()),
                ),
                (
                    TupleType(UVectorType(), UVectorType()),
                    TupleType(UVectorType(), UVectorType()),
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


class Copy(DSLFunctionDef):
    """Copies a vector, returns both the copy and original vector."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (VectorType(), TupleType(VectorType(), VectorType())),
                (UVectorType(), TupleType(UVectorType(), UVectorType())),
            ],
            input_argument,
        )
        self.check_composition(input_argument)
