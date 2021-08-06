from brainlib.pipeline import *
from typing import List, Dict, Optional, Any, Tuple

# TODO: automated output check:
#  Exception if output missing, Exception/Warning if too much outputs, Warning if type checking fails
from brainlib.pipeline import node as brainlib_node, task as brainlib_task


class BasicSelectTask(Task):
    input_variables: List[Variable]
    output_variables: Dict[Optional[str], Variable]

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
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
            return {"a": 5}, "x", []
        else:
            return {"a": 0, "b": "yo"}, None, []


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

    def run(
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"a": 1, "b": False, "c": "bsc"}, None, []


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

    def run(
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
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
        return {"sum": sum}, None, []


class SumIntsNodeSchema(NodeSchema):
    def __init__(self, input_variables: List[Variable]):
        output_variables = {None: [Variable("sum", int)]}
        super().__init__(output_variables, input_variables)

    def create_task(self, node: Node, result_acceptor: ResultAcceptor) -> SumIntsTask:
        task = SumIntsTask(node, result_acceptor)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task


class PrintIntTask(Task):
    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, input: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert len(input) == 1
        sum = 0
        for value in input.values():
            sum += value
            print(value)
        return {}, None, [KeyResultMapping([], Result("sum", sum, int))]


class PrintIntNodeSchema(NodeSchema):
    def create_task(
        self, node: brainlib_node.Node, result_acceptor: ResultAcceptor
    ) -> brainlib_task.Task:
        return PrintIntTask(node, result_acceptor)

    def __init__(self, input_name: str):
        super(PrintIntNodeSchema, self).__init__(
            output_variables={None: []}, input_variables=[Variable(input_name, int)]
        )
