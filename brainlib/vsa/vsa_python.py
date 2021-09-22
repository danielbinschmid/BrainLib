from __future__ import annotations

from typing import TypeVar
from .vsa_implementation import VSAImplementation
from abc import ABC


TVector = TypeVar("TVector")
TUnnormalizedVector = TypeVar("TUnnormalizedVector")


class VSAPythonImplementation(VSAImplementation[TVector, TUnnormalizedVector], ABC):
    """Placeholder for VSA Python implementation specific features."""
