import unittest
from brainlib.pipeline import *

class KeyGenTests(unittest.TestCase):

    def test_to_global_key_and_default_instance(self):
        """3 meta nodes -> [A, B C]. A has one config parameter, B has none and C has two."""
       

        self.assertEqual(True, True)

    def test_to_local_key(self):
        self.assertEqual(True, True)

    def test_register_local_keys(self):
        self.assertEqual(True, True)

    def test_unify_keys(self):
        self.assertEqual(True, True)


if __name__ == "__main__":
    unittest.main()
