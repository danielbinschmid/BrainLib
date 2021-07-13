from .vsa_base import VSABase


class VSAImplementation(VSABase):
    def __init__(self, config=None):
        self.config = config
