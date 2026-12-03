import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "ParserLexer.py"
SAMPLE = ROOT / "prueba.uedge"


class ParserLexerSubmissionTests(unittest.TestCase):
    def test_submission_file_runs_when_copied(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary_directory = Path(directory)
            copied_parser = temporary_directory / "ParserLexer.py"
            copied_program = temporary_directory / "program.uedge"
            shutil.copyfile(SUBMISSION, copied_parser)
            shutil.copyfile(SAMPLE, copied_program)

            result = subprocess.run(
                [sys.executable, str(copied_parser), str(copied_program)],
                cwd=temporary_directory,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "14\n20\n3\n0\n1\n2\n3\n4\n")
        self.assertEqual(result.stderr, "")
        self.assertNotIn("Traceback", result.stderr)

    def test_invalid_examples_match_expected_diagnostics(self):
        expected_outputs = {
            "\n\n\nlet y = x $ 3;": (
                "Error: unexpected token ‘$’ at line 4, character 11\n"
                "Suggestion: remove '$' or replace it with a valid UPRM-Edge operator "
                "at line 4, character 11."
            ),
            "\n\nlet x = 1": (
                "Error: expected ‘;’ at line 3, character 10\n"
                "Suggestion: add ';' at the end of the statement at line 3, character 10."
            ),
            "func f() {\n  print(1);\n  print(2);\n        print(3);": (
                "Error: missing closing '}' at line 4, character 18\n"
                "Suggestion: add '}' to close the block at line 4, character 18."
            ),
        }

        with tempfile.TemporaryDirectory() as directory:
            program = Path(directory) / "invalid.uedge"
            for source, expected_output in expected_outputs.items():
                with self.subTest(source=source):
                    program.write_text(source, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(SUBMISSION), str(program)],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        check=False,
                    )

                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr.strip(), expected_output)
                    self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_invalid_submission_reports_error_without_runtime_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary_directory = Path(directory)
            copied_parser = temporary_directory / "ParserLexer.py"
            invalid_program = temporary_directory / "program.uedge"
            shutil.copyfile(SUBMISSION, copied_parser)
            invalid_program.write_text("let x = 1\n", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(copied_parser), str(invalid_program)],
                cwd=temporary_directory,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertRegex(
            result.stderr,
            r"^Error: .+ at line \d+, character \d+\nSuggestion: .+$",
        )
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_submission_does_not_import_local_project_modules(self):
        source = SUBMISSION.read_text(encoding="utf-8")

        self.assertNotIn("from ast_nodes import", source)
        self.assertNotIn("from lexer import", source)


if __name__ == "__main__":
    unittest.main()
