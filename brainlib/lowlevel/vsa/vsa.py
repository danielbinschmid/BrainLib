class VSA(VSABase):
    def __init__(self, implementation: VSAImplementation, config=None, data=None):
        self.implementation = implementation
        self.config = config
        self.data = data

    def compile(self, dsl_function_def: DSLFunctionDef) -> DSLFunction:
        return self.implementation.compile(dsl_function_def)

    def supports_function(self, dsl_function_def: DSLFunctionDef) -> bool:
        self.implementation.supports_function(dsl_function_def)

    def import_vector(self, vector: VectorType) -> VectorRef:
        self.implementation.import_vector(dsl_function_def)

    def export_vector(self, ref: VectorRef) -> VectorType:
        self.implementation.export_vector(dsl_function_def)

    def delete_vector(self, ref: VectorRef):
        self.implementation.delete_vector(dsl_function_def)
