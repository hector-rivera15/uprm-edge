import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "ParserLexer.py"
MEMORY_PROGRAMS = ROOT / "Programs" / "Memory Track" / "SubProject2"
CORE_PROGRAMS = ROOT / "Programs" / "Valid Core Programs"


class MemoryExecutionTests(unittest.TestCase):
    def test_core_programs_with_runtime_outputs(self):
        examples = {
            "01_hello.uedge": "Hello, UPRM-Edge!\n",
            "02_variables.uedge": "13\n6.28\ntrue\nedge\n",
            "03_operators.uedge": (
                "2\n5\n-3\ntrue\nfalse\ntrue\nfalse\ntrue\nfalse\n20\n"
            ),
            "04_conditionals.uedge": "hot\nbig odd\n",
            "05_loops.uedge": "3\n2\n1\n15\n",
            "06_functions.uedge": "49\n5\n120\n13\n",
            "07_fizzbuzz.uedge": (
                "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n"
                "11\nFizz\n13\n14\nFizzBuzz\n"
            ),
            "08_whitespace_and_comments.uedge": "15\n",
            "11_annotations_and_nested_calls.uedge": "",
            "12_empty_program.uedge": "",
        }

        for filename, expected_stdout in examples.items():
            with self.subTest(program=filename):
                result = self.run_program(CORE_PROGRAMS / filename)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, expected_stdout)
                self.assertEqual(result.stderr, "")

    def test_subproject2_memory_examples(self):
        examples = {
            "01_buffer_report.uedge": ("110\n10\ndone\n", None),
            "02_several_budgets.uedge": (
                "tiny\n1\nmedium\n0\nlarge\n10\n",
                None,
            ),
            "03_budget_per_call.uedge": ("1\n4\n9\n16\n25\nreleased\n", None),
            "04_nested_budgets.uedge": ("5\n10\n-3\n-6\n", None),
            "05_helpers_and_recursion.uedge": ("20\n-94\n", None),
            "06_error_single_array_over_budget.uedge": (
                "",
                "oversized",
            ),
            "07_error_total_over_budget.uedge": ("", "many"),
            "08_error_callee_over_budget.uedge": ("", "callee"),
        }

        for filename, (expected_stdout, failed_function) in examples.items():
            with self.subTest(program=filename):
                result = self.run_program(MEMORY_PROGRAMS / filename)

                if failed_function is None:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, expected_stdout)
                    self.assertEqual(result.stderr, "")
                else:
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, expected_stdout)
                    self.assertIn(
                        f"Error: @memory budget exceeded in '{failed_function}'",
                        result.stderr,
                    )
                self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_budget_is_cumulative_within_a_call(self):
        result = self.run_source(
            "@memory(2kb)\n"
            "func allocate() {\n"
            "    let first = array(int, 256);\n"
            "    let second = array(float, 257);\n"
            "    print(\"unreachable\");\n"
            "}\n"
            "allocate();\n"
        )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Error: @memory budget exceeded in 'allocate'", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_multiple_memory_annotations_use_the_tightest_budget(self):
        result = self.run_source(
            "@memory(2mb)\n"
            "@memory(1kb)\n"
            "func allocate() {\n"
            "    let values = array(int, 257);\n"
            "}\n"
            "allocate();\n"
        )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Error: @memory budget exceeded in 'allocate'", result.stderr)

    def test_runtime_errors_are_written_to_stderr(self):
        result = self.run_source("print(1 / 0);\n")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Error: division by zero", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def run_program(self, path):
        return subprocess.run(
            [sys.executable, str(SUBMISSION), str(path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def run_source(self, source):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "program.uedge"
            path.write_text(source, encoding="utf-8")
            return self.run_program(path)


if __name__ == "__main__":
    unittest.main()
