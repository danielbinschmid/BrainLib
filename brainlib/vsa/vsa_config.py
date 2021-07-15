from collections.abc import Hashable
from typing import Optional

class VSAConfig:
    vsa_id: Hashable
    vector_length: int
    force_implementation: Optional[Hashable]