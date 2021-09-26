from typing import Optional, Union, Tuple

from .dsl_function import DSLFunctionDef
from .dsl_types import (
    ArrayType,
    IntType,
    VectorType,
    UVectorType,
    TupleType,
    VoidType,
    FloatType,
    DSLType,
)


class BindInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - (Vector, Vector[])
         - Binds an array of vectors and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - Vector[]
         - (UVector, Vector[])
         - Binds an array of vectors
       * - normalize=true and new_vector=true
         - UVector[]
         - (Vector, UVector[])
         - Binds an array of unnormalized vectors and normalizes the result
       * - normalize=false
         - UVector[]
         - (UVector, UVector[])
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
        if new_vector:
            io_configurations = [
                _create_io_configuration(ArrayType(VectorType()), output_type),
                _create_io_configuration(ArrayType(UVectorType()), output_type),
            ]
        else:
            io_configurations = [
                _create_io_configuration(ArrayType(output_type), output_type),
            ]
        super().__init__(
            io_configurations,
            input_argument,
        )
        self.check_composition(input_argument)


def Bind(
    input_argument: Optional[DSLFunctionDef] = None, normalize=False, new_vector=False
) -> DSLFunctionDef:
    """Creates a new BindInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        normalize: Flag to specify if the output vector is normalized.
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.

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
       * - normalize=false and new_vector=true
         - Vector[]
         - UVector
         - Binds an array of vectors
       * - normalize=true and new_vector=true
         - UVector[]
         - Vector
         - Binds an array of unnormalized vectors and normalizes the result
       * - normalize=false
         - UVector[]
         - UVector
         - Binds an array of unnormalized vectors, creates a new vector if new_vector
    """
    return BindInternal(input_argument, normalize, new_vector)[0]


class BundleInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - (Vector, Vector[])
         - Bundles an array of vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false and new_vector=true
         - Vector[]
         - (UVector, Vector[])
         - Bundles an array of vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - UVector[]
         - (Vector, UVector[])
         - Bundles an array of unnormalized vector and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - (UVector, UVector[])
         - Bundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - (UVector[], Vector[])
         - (Vector, (UVector[], Vector[]))
         - Bundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - (UVector, (UVector[], Vector[]))
         - Bundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - (Vector, (Vector, float)[])
         - Bundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - (Vector, float)[]
         - (UVector, (Vector, float)[])
         - Bundles an array of vector-weighting-pairs
       * - normalize=true and new_vector=true
         - (UVector, float)[]
         - (Vector, (UVector, float)[])
         - Bundles an array of unnormalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - (UVector, float)[]
         - (UVector, (UVector, float)[])
         - Bundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true and new_vector=true
         - ((UVector, float)[], (Vector, float)[])
         - (Vector, ((UVector, float)[], (Vector, float)[]))
         - Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - (UVector, ((UVector, float)[], (Vector, float)[]))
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
        if new_vector:
            io_configurations = [
                _create_io_configuration(ArrayType(VectorType()), output_type),
                _create_io_configuration(ArrayType(UVectorType()), output_type),
                _create_io_configuration(
                    ArrayType(TupleType(VectorType(), FloatType())), output_type
                ),
                _create_io_configuration(
                    ArrayType(TupleType(UVectorType(), FloatType())), output_type
                ),
                _create_io_configuration(
                    TupleType(ArrayType(UVectorType()), ArrayType(VectorType())),
                    output_type,
                ),
                _create_io_configuration(
                    TupleType(
                        ArrayType(TupleType(UVectorType(), FloatType())),
                        ArrayType(TupleType(VectorType(), FloatType())),
                    ),
                    output_type,
                ),
            ]

        else:
            io_configurations = [
                _create_io_configuration(ArrayType(output_type), output_type),
                _create_io_configuration(
                    ArrayType(TupleType(output_type, FloatType())), output_type
                ),
            ]
            if not normalize:
                io_configurations.extend(
                    [
                        _create_io_configuration(
                            TupleType(
                                ArrayType(UVectorType()), ArrayType(VectorType())
                            ),
                            output_type,
                        ),
                        _create_io_configuration(
                            TupleType(
                                ArrayType(TupleType(UVectorType(), FloatType())),
                                ArrayType(TupleType(VectorType(), FloatType())),
                            ),
                            output_type,
                        ),
                    ]
                )

        super().__init__(
            io_configurations,
            input_argument,
        )
        self.check_composition(input_argument)


def Bundle(
    input_argument: Optional[DSLFunctionDef] = None, normalize=False, new_vector=False
) -> DSLFunctionDef:
    """Creates a new BundleInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        normalize: Flag to specify if the output vector is normalized.
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.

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
       * - normalize=false and new_vector=true
         - Vector[]
         - UVector
         - Bundles an array of vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - UVector[]
         - Vector
         - Bundles an array of unnormalized vector and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - UVector
         - Bundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - (UVector[], Vector[])
         - Vector
         - Bundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - UVector
         - Bundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - Vector
         - Bundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - (Vector, float)[]
         - UVector
         - Bundles an array of vector-weighting-pairs
       * - normalize=true and new_vector=true
         - (UVector, float)[]
         - Vector
         - Bundles an array of unnormalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - (UVector, float)[]
         - UVector
         - Bundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true and new_vector=true
         - ((UVector, float)[], (Vector, float)[])
         - Vector
         - Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - UVector
         - Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs, creates a new vector if new_vector
    """
    return BundleInternal(input_argument, normalize, new_vector)[0]


class PermutateInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Input
         - Output
         - Description
       * - Vector
         - (Vector, Vector)
         - Permutates a vector with the specified permutation one time, creates a new vector if new_vector
       * - UVector
         - UVector, UVector)
         - Permutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
       * - (Vector, int)
         - Vector, Vector)
         - Permutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
       * - (UVector, int)
         - (UVector, UVector)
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
                _create_io_configuration(VectorType(), VectorType()),
                _create_io_configuration(UVectorType(), UVectorType()),
                (
                    TupleType(VectorType(), IntType()),
                    TupleType(VectorType(), VectorType()),
                ),
                (
                    TupleType(UVectorType(), IntType()),
                    TupleType(UVectorType(), UVectorType()),
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


def Permutate(
    input_argument: Optional[DSLFunctionDef] = None, new_vector=False
) -> DSLFunctionDef:
    """Creates a new BundleInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.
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
    return PermutateInternal(input_argument, new_vector)[0]


class UnbindInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - (Vector, Vector[])
         - Unbinds an array of vectors and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - Vector[]
         - (UVector, Vector[])
         - Unbinds an array of vectors
       * - normalize=true and new_vector=true
         - UVector[]
         - (Vector, UVector[])
         - Unbinds an array of unnormalized vectors and normalizes the result
       * - normalize=false
         - UVector[]
         - (UVector, UVector[])
         - Unbinds an array of unnormalized vectors, creates a new vector if new_vector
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
        if new_vector:
            io_configurations = [
                _create_io_configuration(ArrayType(VectorType()), output_type),
                _create_io_configuration(ArrayType(UVectorType()), output_type),
            ]
        else:
            io_configurations = [
                _create_io_configuration(ArrayType(output_type), output_type),
            ]
        super().__init__(
            io_configurations,
            input_argument,
        )
        self.check_composition(input_argument)


def Unbind(
    input_argument: Optional[DSLFunctionDef] = None, normalize=False, new_vector=False
) -> DSLFunctionDef:
    """Creates a new UnbindInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        normalize: Flag to specify if the output vector is normalized.
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.

    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Unbinds an array of vectors and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - Vector[]
         - UVector
         - Unbinds an array of vectors
       * - normalize=true and new_vector=true
         - UVector[]
         - Vector
         - Unbinds an array of unnormalized vectors and normalizes the result
       * - normalize=false
         - UVector[]
         - UVector
         - Unbinds an array of unnormalized vectors, creates a new vector if new_vector
    """
    return UnbindInternal(input_argument, normalize, new_vector)[0]


class UnbundleInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - (Vector, Vector[])
         - Unbundles an array of vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false and new_vector=true
         - Vector[]
         - (UVector, Vector[])
         - Unbundles an array of vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - UVector[]
         - (Vector, UVector[])
         - Unbundles an array of unnormalized vector and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - (UVector, UVector[])
         - Unbundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - (UVector[], Vector[])
         - (Vector, (UVector[], Vector[]))
         - Unbundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - (UVector, (UVector[], Vector[]))
         - Unbundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - (Vector, (Vector, float)[])
         - Unbundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - (Vector, float)[]
         - (UVector, (Vector, float)[])
         - Unbundles an array of vector-weighting-pairs
       * - normalize=true and new_vector=true
         - (UVector, float)[]
         - (Vector, (UVector, float)[])
         - Unbundles an array of unnormalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - (UVector, float)[]
         - (UVector, (UVector, float)[])
         - Unbundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true and new_vector=true
         - ((UVector, float)[], (Vector, float)[])
         - (Vector, ((UVector, float)[], (Vector, float)[]))
         - Unbundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - (UVector, ((UVector, float)[], (Vector, float)[]))
         - Unbundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs, creates a new vector if new_vector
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
        if new_vector:
            io_configurations = [
                _create_io_configuration(ArrayType(VectorType()), output_type),
                _create_io_configuration(ArrayType(UVectorType()), output_type),
                _create_io_configuration(
                    ArrayType(TupleType(VectorType(), FloatType())), output_type
                ),
                _create_io_configuration(
                    ArrayType(TupleType(UVectorType(), FloatType())), output_type
                ),
                _create_io_configuration(
                    TupleType(ArrayType(UVectorType()), ArrayType(VectorType())),
                    output_type,
                ),
                _create_io_configuration(
                    TupleType(
                        ArrayType(TupleType(UVectorType(), FloatType())),
                        ArrayType(TupleType(VectorType(), FloatType())),
                    ),
                    output_type,
                ),
            ]

        else:
            io_configurations = [
                _create_io_configuration(ArrayType(output_type), output_type),
                _create_io_configuration(
                    ArrayType(TupleType(output_type, FloatType())), output_type
                ),
            ]
            if not normalize:
                io_configurations.extend(
                    [
                        _create_io_configuration(
                            TupleType(
                                ArrayType(UVectorType()), ArrayType(VectorType())
                            ),
                            output_type,
                        ),
                        _create_io_configuration(
                            TupleType(
                                ArrayType(TupleType(UVectorType(), FloatType())),
                                ArrayType(TupleType(VectorType(), FloatType())),
                            ),
                            output_type,
                        ),
                    ]
                )
        super().__init__(
            io_configurations,
            input_argument,
        )
        self.check_composition(input_argument)


def Unbundle(
    input_argument: Optional[DSLFunctionDef] = None, normalize=False, new_vector=False
) -> DSLFunctionDef:
    """Creates a new UnbundleInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        normalize: Flag to specify if the output vector is normalized.
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.

    .. list-table::
       :header-rows: 1

       * - Params
         - Input
         - Output
         - Description
       * - normalize=true
         - Vector[]
         - Vector
         - Unbundles an array of vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=false and new_vector=true
         - Vector[]
         - UVector
         - Unbundles an array of vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - UVector[]
         - Vector
         - Unbundles an array of unnormalized vector and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - UVector[]
         - UVector
         - Unbundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true and new_vector=true
         - (UVector[], Vector[])
         - Vector
         - Unbundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, the weighting for each vector = 1
       * - normalize=false
         - (UVector[], Vector[])
         - UVector
         - Unbundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
       * - normalize=true
         - (Vector, float)[]
         - Vector
         - Unbundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
       * - normalize=false and new_vector=true
         - (Vector, float)[]
         - UVector
         - Unbundles an array of vector-weighting-pairs
       * - normalize=true and new_vector=true
         - (UVector, float)[]
         - Vector
         - Unbundles an array of unnormalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - (UVector, float)[]
         - UVector
         - Unbundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
       * - normalize=true and new_vector=true
         - ((UVector, float)[], (Vector, float)[])
         - Vector
         - Unbundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result
       * - normalize=false
         - ((UVector, float)[], (Vector, float)[])
         - UVector
         - Unbundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs, creates a new vector if new_vector
    """
    return UnbundleInternal(input_argument, normalize, new_vector)[0]


class UnpermutateInternal(DSLFunctionDef):
    """
    .. list-table::
       :header-rows: 1

       * - Input
         - Output
         - Description
       * - Vector
         - (Vector, Vector)
         - Unpermutates a vector with the specified permutation one time, creates a new vector if new_vector
       * - UVector
         - (UVector, UVector)
         - Unpermutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
       * - (Vector, int)
         - Vector, Vector)
         - Unpermutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
       * - (UVector, int)
         - (UVector, UVector)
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
                _create_io_configuration(VectorType(), VectorType()),
                _create_io_configuration(UVectorType(), UVectorType()),
                (
                    TupleType(VectorType(), IntType()),
                    TupleType(VectorType(), VectorType()),
                ),
                (
                    TupleType(UVectorType(), IntType()),
                    TupleType(UVectorType(), UVectorType()),
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


def Unpermutate(
    input_argument: Optional[DSLFunctionDef] = None, new_vector=False
) -> DSLFunctionDef:
    """Creates a new BundleInternal and only returns the first result

    Args:
        input_argument: The input argument for the function
        new_vector: Flag to manage initialization of new memory versus overwriting an existing vector.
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
    return UnpermutateInternal(input_argument, new_vector)[0]


class Normalize(DSLFunctionDef):
    """Normalizes an unnormalized vector, returns the the normalized and the original vector."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [(UVectorType(), TupleType(VectorType(), UVectorType()))],
            input_argument,
        )
        self.check_composition(input_argument)


class CalcSimilarityInternal(DSLFunctionDef):
    """Calculates the similarity between two vectors, returns a normalized similarity (0 if orthogonal, 1 if identical, -1 if inverse)."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__(
            [
                (
                    TupleType(VectorType(), VectorType()),
                    TupleType(FloatType(), TupleType(VectorType(), VectorType())),
                ),
                (
                    TupleType(UVectorType(), UVectorType()),
                    TupleType(FloatType(), TupleType(UVectorType(), UVectorType())),
                ),
            ],
            input_argument,
        )
        self.check_composition(input_argument)


def CalcSimilarity(input_argument: Optional[DSLFunctionDef] = None):
    return CalcSimilarityInternal(input_argument)[0]


class RandomVector(DSLFunctionDef):
    """Creates a new random normalized vector."""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(VoidType(), VectorType())], input_argument)
        self.check_composition(input_argument)

    def check_composition(self, input_argument: Optional[DSLFunctionDef]):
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


class BundleIdentityVector(DSLFunctionDef):
    """Creates the Bundle identity vector"""

    def __init__(self, input_argument: Optional[DSLFunctionDef] = None):
        super().__init__([(VoidType(), UVectorType())], input_argument)


def _create_io_configuration(
    input_type: DSLType, output_type: DSLType
) -> Tuple[DSLType, DSLType]:
    """Creates a new io_configuration

    Input type remains the same, output type is a tuple of input_type and output_type

    Args:
        input_type: The input type of the io_configuration
        output_type: The first part of the output type of the io_configuration

    Returns:
        The newly created io_configuration
    """
    return input_type, TupleType(output_type, input_type)
