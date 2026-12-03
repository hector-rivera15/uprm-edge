# UPRM-Edge

UPRM-Edge is a programming language that 

## Setup

Create and activate a virtual environment, then install the project dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage

Run exactly one UPRM-Edge source file through the interpreter:

```bash
python ParserLexer.py prueba.uedge
```

For the Moodle submission, copy and paste the contents of `ParserLexer.py` after
installing PLY from `requirements.txt`. The file includes the lexer, AST
definitions, parser, interpreter, and CLI.

## Repository layout

- `ParserLexer.py` - self-contained lexer, AST, parser, and command-line entry point.
- `prueba.uedge` - small parser smoke-test program.
- `Programs/Valid Core Programs/` - public valid common-core and lexer/parser edge-case examples.
- `Programs/Invalid Core Programs/` - public invalid-input and lexer/parser edge-case examples.
- `Programs/Memory Track/` - public Memory-Aware track examples.
- `Instructions/` - assignment instruction images.
- `requirements.txt` - Python dependencies.

## Selected track

The selected extension is Memory-Aware. The interpreter supports annotations such as
`@memory(40kb)` before a function and array expressions such as
`array(int, 1000)`. Integer and float arrays count as 4 bytes per element; their
allocations are checked against the annotated function's budget on each call.
Memory-budget failures print `ERROR (memory budget exceeded)` and stop the
current run.

## Validation

After installing dependencies, run the tests and execute `.uedge` programs through
the CLI. Program output and concise syntax/runtime language errors go to stdout.
Language errors stop the run and exit with code 0 without a Python traceback;
file and usage errors go to stderr and exit with code 1.
