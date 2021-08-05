from enum import Enum, auto


class ExecutorType(Enum):
    RAY = auto()
    BASIC = auto()


def executor_type_to_str(executor_type: ExecutorType) -> str:
    if executor_type == ExecutorType.RAY:
        return "RAY"
    elif executor_type == ExecutorType.BASIC:
        return "BASIC"
    else:
        raise NotImplementedError()
