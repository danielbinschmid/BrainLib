from __future__ import annotations
import numpy.typing
from typing import List, Tuple, Union
from brainlib.vsa.vsa import VSA, VSAConfig
from brainlib.vsa.vsa_implementation import VSAImplementation


class BSC(
    VSA[numpy.typing.NDArray[bool], Tuple[numpy.typing.NDArray[numpy.intc], int]]
):
    """VSA using binary vectors

    Bind is defined using elementwise xor.
    Bundle is defined by elementwise majority.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, implementations: List[VSAImplementation], config: BSCConfig):
        super().__init__(implementations, config)

    def import_unnormalized_vector(
        self,
        vector: Union[
            numpy.typing.NDArray[numpy.intc],
            Tuple[numpy.typing.NDArray[numpy.intc], int],
        ],
    ):
        if isinstance(vector, tuple):
            return super().import_unnormalized_vector(vector)
        else:
            return super().import_unnormalized_vector((vector, 1))


class BSCConfig(VSAConfig):
    """Simple config for MAPI

    Sets vector length to 10000 by default
    """

    bundle_use_float_weighting: bool
    """If true, Bundles uses floats for weightings, and rounds to ints after the calculation
    Otherwise, each factor is rounded to an int before the calculation"""

    def __init__(
        self, vector_length: int = 10000, bundle_use_float_weighting: bool = False
    ):
        """Creates a new BSCConfig

        Args:
            vector_length: The length of the vector
            bundle_use_float_weighting: If true, Bundles uses floats for weightings, and rounds
            to ints after the calculation. Otherwise, each factor is rounded to an int before the calculation
        """
        super().__init__("MAPI", vector_length)
        self.bundle_use_float_weighting = bundle_use_float_weighting
