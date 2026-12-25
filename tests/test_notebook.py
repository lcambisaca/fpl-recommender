"""Offline checks for the exploration notebook. No calls to FPL."""
import json
import unittest
from pathlib import Path

NOTEBOOK = Path(__file__).resolve().parents[1] / "notebooks" / "FPL_Exploration.ipynb"


class NotebookChecks(unittest.TestCase):
    def setUp(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        self.cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
        self.assertTrue(self.cells)

    def test_python_syntax(self):
        for index, cell in enumerate(self.cells):
            with self.subTest(cell=index):
                compile("".join(cell["source"]), f"cell-{index}", "exec")

    def test_no_saved_errors(self):
        for cell in self.cells:
            for output in cell["outputs"]:
                self.assertNotEqual(output["output_type"], "error")
