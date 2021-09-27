import numpy.typing
from typing import List, Tuple, Union, Optional
from brainlib.vsa.vsa import VSA, VSAConfig
from brainlib.vsa.vsa_implementation import VSAImplementation


class MAPI(VSA[numpy.typing.NDArray[numpy.intc], numpy.typing.NDArray[numpy.intc]]):
    """VSA using Multiply add permutate with intergers

    Bind is defined using elementwise multiplication.
    Bundle is defined by elementwise addition.
    Permutation is implemented as rotary shift.
    """

    def __init__(self, implementations: List[VSAImplementation]):
        super().__init__(implementations, MAPIConfig())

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


class MAPIConfig(VSAConfig):
    """Simple config for MAPI

    Sets vector length to 10000 by default
    """

    def __init__(
        self,
        vector_length: int = 10000,
        random_value_range: Optional[Tuple[int, int]] = None,
    ):
        """
        Args:
            random_value_range: Minimum and maximum integer for random vector creation.
        """
        super().__init__("MAPI", vector_length)
        self.random_value_range = random_value_range or [0, 1]
