from brainlib.pipeline import *
from typing import List, Dict

# TODO: automated output check:
#  Exception if output missing, Exception/Warning if too much outputs, Warning if type checking fails


class BasicSelectTask(Task):
    input_variables: List[Variable]
    output_variables: Dict[Optional[str], Variable]

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(self, input: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
        # print input
        print("BasicSelectTask starts running")
        for variable in self.input_variables:
            assert isinstance(input[variable.identifier], variable.var_type)
            print(
                "The input for variable "
                + variable.identifier
                + " is "
                + str(input[variable.identifier])
            )

        if input["case"]:
            return {"a": 5}, "x"
        else:
            return {"a": 0, "b": "yo"}, None


class BasicSelectNode(NodeSchema):
    def __init__(self):
        output_variables = {
            None: [Variable("a", int), Variable("b", str)],
            "x": [Variable("a", int), Variable("b", str)],
        }
        input_variables = [Variable("vsa", str), Variable("case", bool)]
        super().__init__(output_variables, input_variables)

    def create_task(
        self, node: Node, result_acceptor: ResultAcceptor
    ) -> BasicSelectTask:
        task = BasicSelectTask(node, result_acceptor)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task


class BasicStartTask(Task):
    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(self, input: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
        return {"a": 0, "b": False, "c": "bsc"}, None


class BasicStartNode(NodeSchema):
    def __init__(self):
        output_variables = {
            None: [Variable("a", int), Variable("b", bool), Variable("c", str)]
        }
        super().__init__(output_variables)

    def create_task(
        self, node: Node, result_acceptor: ResultAcceptor
    ) -> BasicStartTask:
        return BasicStartTask(node, result_acceptor)


class SumIntsTask(Task):
    input_variables: List[Variable]
    output_variables: Dict[Optional[str], Variable]

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(self, input: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
        print("AddIntsTask starts running")
        for variable in self.input_variables:
            assert isinstance(input[variable.identifier], variable.var_type)
            print(
                "The input for variable "
                + variable.identifier
                + " is "
                + str(input[variable.identifier])
            )

        sum = 0
        assert isinstance(self.input_variables, List)
        for variable in self.input_variables:
            sum += input[variable.identifier]
        self.result_acceptor.create_result(
            keys=[],
            result=Result(
                "diff_to_first_summand",
                sum - input[self.input_variables[0].identifier],
                int,
            ),
        )
        return {"sum": sum}, None


class SumIntsNodeSchema(NodeSchema):
    def __init__(self, input_variables: List[Variable]):
        output_variables = {None: [Variable("sum", int)]}
        super().__init__(output_variables, input_variables)

    def create_task(self, node: Node, result_acceptor: ResultAcceptor) -> SumIntsTask:
        task = SumIntsTask(node, result_acceptor)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task
