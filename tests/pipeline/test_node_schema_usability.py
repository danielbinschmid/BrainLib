import unittest
from typing import Dict, Any, Tuple, Optional, List, Type

from brainlib.pipeline import *


class RandomTask(TaskExtended):
    input_variables: Dict[str, Type] = {"x": int, "y": int, "z": int, "operation": str}
    output_variables: Dict[Optional[str], Dict[str, Type]] = {None: {"result": int}}
    schema_name = "RandomTask"

    def __init__(self, node: Node):
        super().__init__(node)

    def run(
        self, inputs: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str], List[KeyResultMapping]]:
        assert "x" in inputs
        assert "y" in inputs
        assert "z" in inputs
        assert "operation" in inputs
        if inputs["operation"] == "sum":
            result = inputs["x"] + inputs["y"] + inputs["z"]
        elif inputs["operation"] == "product":
            result = inputs["x"] * inputs["y"] * inputs["z"]
        else:
            raise NotImplementedError("specified operation not implemented")
        return {"result": int(result)}, None, []


@task_decorator
def hello_world(switch: int) -> str:
    if switch <= 0:
        return "smaller than 0"
    else:
        return "bigger than 0"


@generate_node_schema
def gen_hello_world_schema(switch: int) -> str:
    if switch <= 0:
        return "smaller than 0"
    else:
        return "bigger than 0"


@task_decorator
def multiple_outputs(switch: int) -> Tuple[str, int]:
    if switch <= 0:
        return "smaller than 0", switch
    else:
        return "bigger than 0", switch


@generate_node_schema
def gen_multiple_outputs(switch: int) -> Tuple[str, int]:
    if switch <= 0:
        return "smaller than 0", switch
    else:
        return "bigger than 0", switch


@task_decorator
def multiple_inputs(switch: int, case: int) -> Tuple[str, int]:
    if switch <= 0:
        return "smaller than 0", case
    else:
        return "bigger than 0", case


@generate_node_schema
def gen_multiple_inputs(switch: int, case: int) -> Tuple[str, int]:
    if switch <= 0:
        return "smaller than 0", case
    else:
        return "bigger than 0", case


@task_decorator
def no_annotations(switch, case):
    if switch <= 0:
        return "smaller than 0", case
    else:
        return "bigger than 0", case


@generate_node_schema
def gen_no_annotations(switch, case):
    if switch <= 0:
        return "smaller than 0", case
    else:
        return "bigger than 0", case


class Usability(unittest.TestCase):
    def test_task_extended(self):
        """Tests whether TaskExtended can be used in the intended way."""
        self.assertTrue(callable(RandomTask.get_node_schema))
        random_task_node_schema = RandomTask.get_node_schema()
        self.assertTrue(len(random_task_node_schema.input_variables) == 4)
        self.assertTrue(len(random_task_node_schema.output_variables) == 1)
        self.assertTrue(len(random_task_node_schema.output_variables[None]) == 1)
        self.assertTrue(random_task_node_schema.input_variables[0].identifier == "x")
        self.assertTrue(random_task_node_schema.input_variables[1].identifier == "y")
        self.assertTrue(random_task_node_schema.input_variables[2].identifier == "z")
        self.assertTrue(
            random_task_node_schema.input_variables[3].identifier == "operation"
        )
        self.assertTrue(
            random_task_node_schema.output_variables[None][0].identifier == "result"
        )
        for i in range(3):
            self.assertTrue(random_task_node_schema.input_variables[i].var_type == int)
        self.assertTrue(random_task_node_schema.input_variables[3].var_type == str)
        self.assertTrue(
            random_task_node_schema.output_variables[None][0].var_type == int
        )

        random_node = Node("a", random_task_node_schema)
        meta_node = MetaNode("A", random_node, random_node, MetaNodeConfigSchema({}))
        meta_pipeline = MetaPipeline("pipeline_A", [meta_node])
        config_instance = InstanceMetaPipelineConfig(
            meta_pipeline, [InstanceMetaNodeConfig(meta_node, {})]
        )
        random_task = random_task_node_schema.create_task(random_node)
        self.assertTrue(isinstance(random_task, Task))
        outputs, case, profiling = random_task.run(
            {"x": 1, "y": 2, "z": 3, "operation": "sum"}
        )
        self.assertTrue(outputs["result"] == 6)
        self.assertTrue(type(outputs["result"]) == int)
        self.assertTrue(len(outputs) == 1)
        self.assertTrue(case is None)
        self.assertTrue(profiling == [])

    def test_node_schema_decorator_hello_world(self):
        print(f"{gen_hello_world_schema.id}\n {gen_hello_world_schema.input_variables}\n {gen_hello_world_schema.output_variables}")
        self.assertTrue(len(gen_hello_world_schema.input_variables) == 1)
        self.assertTrue(len(gen_hello_world_schema.output_variables) == 1)
        self.assertTrue(None in gen_hello_world_schema.output_variables)
        self.assertTrue(len(gen_hello_world_schema.output_variables[None]) == 1)
        self.assertTrue(gen_hello_world_schema.input_variables[0].identifier == "switch")
        self.assertTrue(gen_hello_world_schema.input_variables[0].var_type == int)
        print(gen_hello_world_schema.output_variables[None][0].var_type)
        self.assertTrue(
            gen_hello_world_schema.output_variables[None][0].identifier == "return_0"
        )
        self.assertTrue(gen_hello_world_schema.output_variables[None][0].var_type == str)

        random_node = Node("a", gen_hello_world_schema)
        meta_node = MetaNode("A", random_node, random_node, MetaNodeConfigSchema({}))
        meta_pipeline = MetaPipeline("pipeline_A", [meta_node])
        config_instance = InstanceMetaPipelineConfig(
            meta_pipeline, [InstanceMetaNodeConfig(meta_node, {})]
        )
        random_task = gen_hello_world_schema.create_task(random_node)
        self.assertTrue(isinstance(random_task, Task))
        outputs, case, profiling = random_task.run({"switch": -1})
        print(outputs)
        self.assertTrue(outputs["return_0"] == "smaller than 0")
        self.assertTrue(len(outputs) == 1)
        self.assertTrue(case is None)
        self.assertTrue(profiling == [])
        outputs, case, profiling = random_task.run({"switch": 1})
        self.assertTrue(outputs["return_0"] == "bigger than 0")

    def test_task_decorator_hello_world(self):
        """Tests whether the task_decorator can be used in the intended way for a simple case."""
        hello_world_schema = hello_world.get_node_schema()
        print(f"{hello_world_schema.id}\n {hello_world_schema.input_variables}\n {hello_world_schema.output_variables}")
        self.assertTrue(len(hello_world_schema.input_variables) == 1)
        self.assertTrue(len(hello_world_schema.output_variables) == 1)
        self.assertTrue(None in hello_world_schema.output_variables)
        self.assertTrue(len(hello_world_schema.output_variables[None]) == 1)
        self.assertTrue(hello_world_schema.input_variables[0].identifier == "switch")
        self.assertTrue(hello_world_schema.input_variables[0].var_type == int)
        print(hello_world_schema.output_variables[None][0].var_type)
        self.assertTrue(
            hello_world_schema.output_variables[None][0].identifier == "return_0"
        )
        self.assertTrue(hello_world_schema.output_variables[None][0].var_type == str)

        random_node = Node("a", hello_world_schema)
        meta_node = MetaNode("A", random_node, random_node, MetaNodeConfigSchema({}))
        meta_pipeline = MetaPipeline("pipeline_A", [meta_node])
        config_instance = InstanceMetaPipelineConfig(
            meta_pipeline, [InstanceMetaNodeConfig(meta_node, {})]
        )
        random_task = hello_world_schema.create_task(random_node)
        self.assertTrue(isinstance(random_task, Task))
        outputs, case, profiling = random_task.run({"switch": -1})
        print(outputs)
        self.assertTrue(outputs["return_0"] == "smaller than 0")
        self.assertTrue(len(outputs) == 1)
        self.assertTrue(case is None)
        self.assertTrue(profiling == [])
        outputs, case, profiling = random_task.run({"switch": 1})
        self.assertTrue(outputs["return_0"] == "bigger than 0")

    def test_task_decorator_multiple_outputs(self):
        """Tests whether the task_decorator can be used in the intended way for a function with multiple outputs."""
        schema = multiple_outputs.get_node_schema()
        print(schema.output_variables[None][0].var_type)
        self.assertTrue(len(schema.output_variables) == 1)
        self.assertTrue(len(schema.output_variables[None]) == 2)
        self.assertTrue(schema.output_variables[None][0].identifier == "return_0")
        self.assertTrue(schema.output_variables[None][1].identifier == "return_1")
        self.assertTrue(schema.output_variables[None][0].var_type == str)
        self.assertTrue(schema.output_variables[None][1].var_type == int)

    def test_node_schema_decorator_multiple_outputs(self):
        schema = gen_multiple_outputs
        print(schema.output_variables[None][0].var_type)
        self.assertTrue(len(schema.output_variables) == 1)
        self.assertTrue(len(schema.output_variables[None]) == 2)
        self.assertTrue(schema.output_variables[None][0].identifier == "return_0")
        self.assertTrue(schema.output_variables[None][1].identifier == "return_1")
        self.assertTrue(schema.output_variables[None][0].var_type == str)
        self.assertTrue(schema.output_variables[None][1].var_type == int)

    def test_multiple_task_decorators(self):
        """Tests whether the task_decorator can be used in the intended way if used two times."""
        schema = multiple_outputs.get_node_schema()
        hello_world_schema = hello_world.get_node_schema()
        self.assertTrue(len(hello_world_schema.input_variables) == 1)
        self.assertTrue(len(hello_world_schema.output_variables[None]) == 1)
        self.assertTrue(len(schema.output_variables[None]) == 2)
        self.assertTrue(len(schema.input_variables) == 1)

    def test_multiple_generate_node_schema(self):
        """Tests whether the task_decorator can be used in the intended way if used two times."""
        schema = gen_multiple_outputs
        hello_world_schema = gen_hello_world_schema
        self.assertTrue(len(hello_world_schema.input_variables) == 1)
        self.assertTrue(len(hello_world_schema.output_variables[None]) == 1)
        self.assertTrue(len(schema.output_variables[None]) == 2)
        self.assertTrue(len(schema.input_variables) == 1)

    def test_task_decorator_multiple_inputs(self):
        """Tests whether the task_decorator can be used in the intended way for a function with multiple inputs."""
        schema = multiple_inputs.get_node_schema()
        self.assertTrue(len(schema.input_variables) == 2)

    def test_generate_node_schema_multiple_inputs(self):
        """Tests whether the task_decorator can be used in the intended way for a function with multiple inputs."""
        schema = gen_multiple_inputs
        self.assertTrue(len(schema.input_variables) == 2)

    def test_task_decorator_no_annotations(self):
        """Tests whether the task_decorator can be used in the intended way for a function without annotations."""
        no_annotations_schema = no_annotations.get_node_schema()
        self.assertTrue(len(no_annotations_schema.input_variables) == 2)
        self.assertTrue(len(no_annotations_schema.output_variables[None]) == 1)
        self.assertTrue(len(no_annotations_schema.output_variables) == 1)
        self.assertTrue(
            no_annotations_schema.output_variables[None][0].identifier == "return_0"
        )
        self.assertTrue(no_annotations_schema.input_variables[0].identifier == "switch")
        self.assertTrue(no_annotations_schema.input_variables[1].identifier == "case")
        self.assertTrue(no_annotations_schema.input_variables[0].var_type == Any)
        self.assertTrue(no_annotations_schema.input_variables[1].var_type == Any)
        self.assertTrue(no_annotations_schema.output_variables[None][0].var_type == Any)

    def test_generate_node_schema_no_annotations(self):
        """Tests whether the task_decorator can be used in the intended way for a function without annotations."""
        no_annotations_schema = gen_no_annotations
        self.assertTrue(len(no_annotations_schema.input_variables) == 2)
        self.assertTrue(len(no_annotations_schema.output_variables[None]) == 1)
        self.assertTrue(len(no_annotations_schema.output_variables) == 1)
        self.assertTrue(
            no_annotations_schema.output_variables[None][0].identifier == "return_0"
        )
        self.assertTrue(no_annotations_schema.input_variables[0].identifier == "switch")
        self.assertTrue(no_annotations_schema.input_variables[1].identifier == "case")
        self.assertTrue(no_annotations_schema.input_variables[0].var_type == Any)
        self.assertTrue(no_annotations_schema.input_variables[1].var_type == Any)
        self.assertTrue(no_annotations_schema.output_variables[None][0].var_type == Any)

if __name__ == "__main__":
    unittest.main()
