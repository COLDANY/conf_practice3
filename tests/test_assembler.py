import unittest
from pathlib import Path

from src.assembler import assemble, parse_command


class AssemblerTests(unittest.TestCase):
    def test_examples_from_pdf(self):
        path = Path(__file__).with_name("program.csv")
        self.assertEqual(assemble(path), [
            {"A": 72, "B": 13, "C": 368},
            {"A": 16, "B": 7, "C": 13},
            {"A": 37, "B": 1, "C": 47, "D": 22},
            {"A": 56, "B": 8, "C": 27, "D": 121},
        ])

    def test_invalid_commands(self):
        for line in ["ADD,1,2", "READ,1", "LOAD,32,1", "POW,1,x,2",
                     "WRITE,0,-1,0", "LOAD,0,2097152"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse_command(line.split(","))
