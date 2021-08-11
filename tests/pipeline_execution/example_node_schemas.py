from brainlib.pipeline import *
from typing import List, Dict, Optional, Any, Tuple, Type

# TODO: automated output check:
#  Exception if output missing, Exception/Warning if too much outputs, Warning if type checking fails
from brainlib.pipeline import node as pipeline_node, task as pipeline_task


class BasicSelectTask(Task):
    input_variables: Dict[str, Type]

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        # print input
        print("BasicSelectTask starts running")
        for variable in self.input_variables:
            assert isinstance(inputs[variable], self.input_variables[variable])
            print("The input for variable " + variable + " is " + str(inputs[variable]))

        if inputs["case"]:
            return {"a": 5}, "x", []
        else:
            return {"a": 0, "b": "yo"}, None, []


class BasicSelectNode(NodeSchema):
    def __init__(self):
        output_variables = {None: {"a": int, "b": str}, "x": {"a": int, "b": str}}
        input_variables = {"vsa": str, "case": bool}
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
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"a": 1, "b": False, "c": "bsc"}, None, []


class BasicStartNode(NodeSchema):
    def __init__(self):
        output_variables = {None: {"a": int, "b": bool, "c": str}}
        super().__init__(output_variables)

    def create_task(
        self, node: Node, result_acceptor: ResultAcceptor
    ) -> BasicStartTask:
        return BasicStartTask(node, result_acceptor)


class DynamicStartTask(Task):
    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        return {"x": [1, 2, 3]}, None, []


class DynamicStartNodeSchema(NodeSchema):
    def __init__(self):
        super().__init__(output_variables={None: {"x": List}})

    def create_task(
        self, node: Node, result_acceptor: ResultAcceptor
    ) -> pipeline_task.Task:
        return DynamicStartTask(node, result_acceptor)


class SumIntsTask(Task):
    input_variables: List[Variable]
    output_variables: Dict[Optional[str], Variable]

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        print("AddIntsTask starts running")
        for variable in self.input_variables:
            assert isinstance(inputs[variable.identifier], variable.var_type)
            print(
                "The input for variable "
                + variable.identifier
                + " is "
                + str(inputs[variable.identifier])
            )

        sum = 0
        assert isinstance(self.input_variables, List)
        for variable in self.input_variables:
            sum += inputs[variable.identifier]
        return {"sum": sum}, None, []


class SumIntsNodeSchema(NodeSchema):
    def __init__(self, input_variables: Dict[str, Type]):
        output_variables = {None: {"sum": int}}
        super().__init__(output_variables, input_variables)

    def create_task(self, node: Node, result_acceptor: ResultAcceptor) -> SumIntsTask:
        task = SumIntsTask(node, result_acceptor)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task


class PrintIntTask(Task):
    input_is_list: bool

    def __init__(self, node: Node, result_acceptor: ResultAcceptor):
        super().__init__(node, result_acceptor)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert len(inputs) == 1
        sum_ = 0
        for value in inputs.values():
            if self.input_is_list:
                for x in value:
                    sum_ += x
            else:
                sum_ += value
            print(value)
        return {}, None, [KeyResultMapping([], Result("sum", sum_, int))]


class PrintIntNodeSchema(NodeSchema):
    input_is_list: bool

    def create_task(
        self, node: pipeline_node.Node, result_acceptor: ResultAcceptor
    ) -> pipeline_task.Task:
        task = PrintIntTask(node, result_acceptor)
        task.input_is_list = self.input_is_list
        return task

    def __init__(self, input_name: str, list_input: bool = False):
        self.input_is_list = list_input
        if list_input:
            super(PrintIntNodeSchema, self).__init__(
                output_variables={None: {}}, input_variables={input_name: List}
            )
        else:
            super(PrintIntNodeSchema, self).__init__(
                output_variables={None: {}}, input_variables={input_name: int}
            )
