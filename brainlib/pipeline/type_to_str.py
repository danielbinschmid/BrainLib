import re
from typing import Any


def type_to_str(type_: Any) -> str:
    """Transforms a type annotation to a string

    Args:
        type_: The type annotation to transform

    Returns:
        A human readable string representing the type annotation
    """
    raw_str = str(type_)
    return re.sub(r"(<class\s*')|('>)|([a-zA-Z0-9_]+\.)", "", raw_str)
