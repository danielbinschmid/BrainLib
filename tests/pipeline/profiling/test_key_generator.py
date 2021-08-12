import unittest
from brainlib.pipeline import *
from brainlib.pipeline.profiling.meta_pipeline_results import WrongMetricTypeException


class KeyGenTests(unittest.TestCase):
    def test_to_global_key(self):
        """3 meta nodes -> [A, B C]. A has one config parameter, B has none and C has two."""
        A = MetaNode("A", config_schema=MetaNodeConfigSchema({"1": (int, 5)}))
        B = MetaNode("B")
        C = MetaNode(
            "C",
            config_schema=MetaNodeConfigSchema(
                {"2": (str, "brainlib"), "3": (float, 0.5)}
            ),
        )
        pipeline = MetaPipeline("pipeline", [A, B, C])
        pipeline_config_schema = MetaPipelineConfigSchema(pipeline)
        default_instance = pipeline_config_schema.create_default_instance()
        global_key = pipeline.key_generator.to_global_key(default_instance, B)
        for i in range(3):
            self.assertTrue(global_key[i].identifier == str(i + 1))
        self.assertTrue(global_key[3].identifier == "meta_node")
        self.assertTrue(global_key[0].value == "5")
        self.assertTrue(global_key[1].value == "brainlib")
        self.assertTrue(global_key[2].value == "0.5")
        self.assertTrue(global_key[3].value == B.id)

    def test_to_local_key(self):
        key_gen = KeyGenerator(MetaPipeline("pipeline", []))
        key_gen.to_local_key([Key("1", "1_a"), Key("2", "2_a")])
        key_gen.to_local_key([Key("3", "3_a")])
        key_gen.to_local_key([Key("2", "2_b")])
        key_gen.to_local_key([Key("4", "4_a")])
        local_keys = key_gen.to_local_key([Key("1", "1_b"), Key("4", "4_b")])
        for i in range(4):
            self.assertTrue(local_keys[i].identifier == str(i + 1))
        self.assertTrue(local_keys[0].value == "1_b")
        self.assertTrue(local_keys[1].value == None)
        self.assertTrue(local_keys[2].value == None)
        self.assertTrue(local_keys[3].value == "4_b")

    def test_register_local_keys(self):
        key_gen = KeyGenerator(MetaPipeline("pipeline", []))
        key_gen.register_local_keys({"1", "2"})
        self.assertTrue("1" in key_gen.local_key_schema)
        self.assertTrue("2" in key_gen.local_key_schema)

    def test_unify_keys(self):
        """Tests if KeyGenerator.unify_keys() unifies the keys in the intended way."""
        local_keys = []
        A = MetaNode("A", config_schema=MetaNodeConfigSchema({"1": (int, 5)}))
        B = MetaNode("B")
        C = MetaNode(
            "C",
            config_schema=MetaNodeConfigSchema(
                {"2": (str, "brainlib"), "3": (float, 0.5)}
            ),
        )
        pipeline = MetaPipeline("pipeline", [A, B, C])
        key_gen = KeyGenerator(pipeline)
        local_keys.append(key_gen.to_local_key([Key("1", "1_a"), Key("2", "2_a")]))
        local_keys.append(key_gen.to_local_key([Key("3", "3_a")]))
        local_keys.append(key_gen.to_local_key([Key("2", "2_b")]))
        local_keys.append(key_gen.to_local_key([Key("4", "4_a")]))
        local_keys.append(key_gen.to_local_key([Key("1", "1_b"), Key("4", "4_b")]))
        key_result_mappings = []
        for local_key in local_keys:
            key_result_mappings.append(
                KeyResultMapping(local_key, Result("something", 0.4, float))
            )
        unified_mappings = key_gen.unify_keys(key_result_mappings, prefixes=True)
        unified_keys = [mapping.keys for mapping in unified_mappings]
        for unified_key in unified_keys:
            self.assertTrue(len(unified_key) == 9)
            self.assertTrue(unified_key[0].identifier == "c:1")
            self.assertTrue(unified_key[1].identifier == "c:2")
            self.assertTrue(unified_key[2].identifier == "c:3")
            self.assertTrue(unified_key[3].identifier == "meta_node")
            self.assertTrue(unified_key[4].identifier == "l:1")
            self.assertTrue(unified_key[5].identifier == "l:2")
            self.assertTrue(unified_key[6].identifier == "l:3")
            self.assertTrue(unified_key[7].identifier == "l:4")
            self.assertTrue(unified_key[8].identifier == "metric")

        unified_mappings = key_gen.unify_keys(key_result_mappings, prefixes=False)
        unified_keys = [mapping.keys for mapping in unified_mappings]
        for unified_key in unified_keys:
            self.assertTrue(len(unified_key) == 9)
            self.assertTrue(unified_key[0].identifier == "1")
            self.assertTrue(unified_key[1].identifier == "2")
            self.assertTrue(unified_key[2].identifier == "3")
            self.assertTrue(unified_key[3].identifier == "meta_node")
            self.assertTrue(unified_key[4].identifier == "1")
            self.assertTrue(unified_key[5].identifier == "2")
            self.assertTrue(unified_key[6].identifier == "3")
            self.assertTrue(unified_key[7].identifier == "4")
            self.assertTrue(unified_key[8].identifier == "metric")

    def test_adding_same_metric_different_types(self):
        """Tests whether an exception is thrown if a metric with the wrong type is added."""
        results = MetaPipelineResults(MetaPipeline("A", []), [])
        results.add_key_result_mapping(KeyResultMapping([], Result("a", 1, int)))
        with self.assertRaises(WrongMetricTypeException) as context:
            results.add_key_result_mapping(KeyResultMapping([], Result("a", "yo", str)))

        self.assertTrue(
            "New profiling result of metric a is not compatible with the intended metric type"
            in str(context.exception)
        )


if __name__ == "__main__":
    unittest.main()
