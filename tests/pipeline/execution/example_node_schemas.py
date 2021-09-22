from brainlib.pipeline import *
from typing import List, Dict, Optional, Any, Tuple, Type

# TODO: automated output check:
#  Exception if output missing, Exception/Warning if too much outputs, Warning if type checking fails
from brainlib.pipeline import node as pipeline_node, task as pipeline_task


class BasicSelectTask(Task):
    """Basic select Task with two cases, a None case and a case which is referenced by 'case'."""

    input_variables: Dict[str, Type]

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        # print input
        print("BasicSelectTask starts running")
        for variable in self.input_variables:
            assert isinstance(inputs[variable], self.input_variables[variable])
            print("The input for variable " + variable + " is " + str(inputs[variable]))

        if inputs["case"]:
            return {"a": 5}, "x"
        else:
            return {"a": 0, "b": "yo"}, None


class BasicSelectNode(NodeSchema):
    """NodeSchema of BasicSelectTask."""

    def __init__(self):
        output_variables = {None: {"a": int, "b": str}, "x": {"a": int, "b": str}}
        input_variables = {"vsa": str, "case": bool}
        super().__init__("node", output_variables, input_variables)

    def create_task(self, node: Node) -> BasicSelectTask:
        task = BasicSelectTask(node)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task


class BasicStartTask(Task):
    """Basic start task without inputs and 3 output variables. No profiling results."""

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        return {"a": 1, "b": False, "c": "bsc"}, None


class BasicStartNode(NodeSchema):
    """NodeSchema of BasicStartTask."""

    def __init__(self):
        output_variables = {None: {"a": int, "b": bool, "c": str}}
        super().__init__("basic_start_node_schema", output_variables)

    def create_task(self, node: Node) -> BasicStartTask:
        return BasicStartTask(node)


class DynamicStartTask(Task):
    """Start task with a list as output variable."""

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        return {"x": [1, 2, 3]}, None


class DynamicStartNodeSchema(NodeSchema):
    """NodeSchema of the DynamicStartTask."""

    def __init__(self):
        super().__init__(
            "dynamic_start_node_schema", output_variables={None: {"x": List}}
        )

    def create_task(self, node: Node) -> pipeline_task.Task:
        return DynamicStartTask(node)


class SumIntsTask(Task):
    """Sums ints."""

    input_variables: List[Variable]
    output_variables: Dict[Optional[str], Variable]

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        print("AddIntsTask starts running")
        for variable in self.input_variables:
            assert isinstance(inputs[variable.identifier], variable.var_type)
            print(
                "The input for variable "
                + variable.identifier
                + " is "
                + str(inputs[variable.identifier])
            )

        sum_ = 0
        assert isinstance(self.input_variables, List)
        for variable in self.input_variables:
            sum_ += inputs[variable.identifier]
        return {"sum": sum_}, None


class SumIntsNodeSchema(NodeSchema):
    """NodeSchema of SumIntsTask."""

    def __init__(self, input_variables: Dict[str, Type]):
        output_variables = {None: {"sum": int}}
        super().__init__("sum_ints_node_schema", output_variables, input_variables)

    def create_task(self, node: Node) -> SumIntsTask:
        task = SumIntsTask(node)
        task.input_variables = self.input_variables
        task.output_variables = self.output_variables
        return task


class PrintIntTask(Task):
    """Prints an integer and profiles it."""

    input_is_list: bool

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any], result_acceptor: ResultAcceptor
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        assert len(inputs) == 1
        sum_ = 0
        for value in inputs.values():
            if self.input_is_list:
                for x in value:
                    sum_ += x
            else:
                sum_ += value
            print(value)
        result_acceptor.add_result(sum=Param(sum_, int))
        return {}, None


class PrintIntNodeSchema(NodeSchema):
    """NodeSchema of PrintIntTask."""

    input_is_list: bool

    def create_task(self, node: pipeline_node.Node) -> pipeline_task.Task:
        task = PrintIntTask(node)
        task.input_is_list = self.input_is_list
        return task

    def __init__(self, input_name: str, list_input: bool = False):
        self.input_is_list = list_input
        if list_input:
            super(PrintIntNodeSchema, self).__init__(
                "print_int_node_schema",
                output_variables={None: {}},
                input_variables={input_name: List},
            )
        else:
            super(PrintIntNodeSchema, self).__init__(
                "print_int_node_schema",
                output_variables={None: {}},
                input_variables={input_name: int},
            )
