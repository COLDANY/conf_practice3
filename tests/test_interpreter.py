import unittest
from pathlib import Path

from src.assembler import assemble, encode_command
from src.interpreter import execute


class InterpreterTests(unittest.TestCase):
    def test_copy(self):
        path = Path(__file__).with_name("copy.csv")
        program = b"".join(encode_command(row) for row in assemble(path))
        memory = execute(program)
        self.assertEqual(memory, {
            10: 7, 11: 42, 12: 19,
            13: 7, 14: 42, 15: 19,
        })
