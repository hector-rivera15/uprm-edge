import unittest
from ParserLexer import (
    RuntimeExecutionError,
    Environment,
    IntegerLiteral,
    FloatLiteral,
    BooleanLiteral,
    StringLiteral,
    Identifier,
    Binary,
    Unary,
    Call,
    evaluate,
    parse_source,
)



class InterpreterTests(unittest.TestCase):

    # Runtime exception

    def test_runtime_execution_error(self):
        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: division by zero"
        ):
            raise RuntimeExecutionError(
                "Error: division by zero"
            )

    # Environment initialization

    def test_environment_starts_empty(self):
        env = Environment()
        self.assertEqual(env.variables, {})

    def test_environments_are_independent(self):
        env1 = Environment()
        env2 = Environment()

        env1.declare("x", 10)

        self.assertEqual(env2.variables, {})

    # Variable declaration

    def test_variable_declaration(self):
        env = Environment()
        env.declare("x", 10)

        self.assertEqual(env.variables["x"], 10)

    def test_different_variable_types(self):
        env = Environment()

        env.declare("integer", 10)
        env.declare("floating", 3.14)
        env.declare("boolean", True)
        env.declare("string", "UPRM")

        self.assertEqual(env.get("integer"), 10)
        self.assertEqual(env.get("floating"), 3.14)
        self.assertIs(env.get("boolean"), True)
        self.assertEqual(env.get("string"), "UPRM")

    # Variable lookup

    def test_variable_lookup(self):
        env = Environment()
        env.declare("x", 10)

        self.assertEqual(env.get("x"), 10)

    def test_undefined_variable_lookup(self):
        env = Environment()

        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: undefined variable 'unknown'"
        ):
            env.get("unknown")

    # Variable reassignment

    def test_variable_reassignment(self):
        env = Environment()
        env.declare("x", 10)
        env.assign("x", 25)

        self.assertEqual(env.get("x"), 25)

    def test_undefined_variable_assignment(self):
        env = Environment()

        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: undefined variable 'unknown'"
        ):
            env.assign("unknown", 10)

    # Nested environments

    def test_parent_variable_lookup(self):
        parent = Environment()
        parent.declare("x", 10)

        child = Environment(parent)

        self.assertEqual(child.get("x"), 10)

    def test_parent_variable_assignment(self):
        parent = Environment()
        parent.declare("x", 10)

        child = Environment(parent)
        child.assign("x", 25)

        self.assertEqual(parent.get("x"), 25)

    def test_child_variable_is_local(self):
        parent = Environment()
        child = Environment(parent)

        child.declare("y", 20)

        self.assertEqual(child.get("y"), 20)

        with self.assertRaises(RuntimeExecutionError):
            parent.get("y")

    def test_variable_shadowing(self):
        parent = Environment()
        parent.declare("x", 10)

        child = Environment(parent)
        child.declare("x", 50)

        self.assertEqual(child.get("x"), 50)
        self.assertEqual(parent.get("x"), 10)

        child.assign("x", 100)

        self.assertEqual(child.get("x"), 100)
        self.assertEqual(parent.get("x"), 10)

    def test_multiple_nested_environments(self):
        global_env = Environment()
        global_env.declare("x", 10)

        child = Environment(global_env)
        grandchild = Environment(child)

        self.assertEqual(grandchild.get("x"), 10)

        grandchild.assign("x", 30)

        self.assertEqual(global_env.get("x"), 30)

    def test_undefined_variable_in_nested_environment(self):
        parent = Environment()
        child = Environment(parent)

        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: undefined variable 'unknown'"
        ):
            child.get("unknown")

        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: undefined variable 'unknown'"
        ):
            child.assign("unknown", 10)



class ExpressionTests(unittest.TestCase):

    def setUp(self):
        self.env = Environment()

    # Primitive literals

    def test_integer_literal(self):
        result = evaluate(IntegerLiteral(value=10), self.env)

        self.assertEqual(result, 10)
        self.assertIs(type(result), int)

    def test_float_literal(self):
        result = evaluate(FloatLiteral(value=3.14), self.env)

        self.assertEqual(result, 3.14)
        self.assertIs(type(result), float)

    def test_boolean_literals(self):
        self.assertIs(
            evaluate(BooleanLiteral(value=True), self.env),
            True
        )

        self.assertIs(
            evaluate(BooleanLiteral(value=False), self.env),
            False
        )

    def test_string_literal(self):
        result = evaluate(StringLiteral(value="UPRM"), self.env)

        self.assertEqual(result, "UPRM")

    # Identifiers

    def test_identifier(self):
        self.env.declare("x", 10)

        result = evaluate(Identifier(name="x"), self.env)

        self.assertEqual(result, 10)

    def test_undefined_identifier(self):
        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: undefined variable 'unknown'"
        ):
            evaluate(Identifier(name="unknown"), self.env)

    # Arithmetic operators

    def test_addition(self):
        self.assertEqual(self.eval_expression("5 + 3"), 8)

    def test_subtraction(self):
        self.assertEqual(self.eval_expression("10 - 4"), 6)

    def test_multiplication(self):
        self.assertEqual(self.eval_expression("4 * 5"), 20)

    def test_integer_division(self):
        result = self.eval_expression("10 / 2")

        self.assertEqual(result, 5)
        self.assertIs(type(result), int)

    def test_negative_integer_division(self):
        result = self.eval_expression("-10 / 2")

        self.assertEqual(result, -5)
        self.assertIs(type(result), int)

    def test_float_division(self):
        result = self.eval_expression("10.0 / 2")

        self.assertEqual(result, 5.0)
        self.assertIs(type(result), float)

    def test_mixed_arithmetic(self):
        result = self.eval_expression("5 + 3.0")

        self.assertEqual(result, 8.0)
        self.assertIs(type(result), float)

    def test_modulo(self):
        self.assertEqual(self.eval_expression("10 % 3"), 1)

    def test_division_by_zero(self):
        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: division by zero"
        ):
            self.eval_expression("10 / 0")

    def test_modulo_by_zero(self):
        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: division by zero"
        ):
            self.eval_expression("10 % 0")

    # Operator precedence

    def test_operator_precedence(self):
        self.assertEqual(
            self.eval_expression("5 + 3 * 2"), 11
        )

    def test_parentheses(self):
        self.assertEqual(
            self.eval_expression("(5 + 3) * 2"), 16
        )

    def test_arithmetic_with_variables(self):
        self.env.declare("x", 10)
        self.env.declare("y", 5)

        self.assertEqual(
            self.eval_expression("x + y * 2"), 20
        )

    # Unary minus

    def test_negative_literal(self):
        self.assertEqual(self.eval_expression("-5"), -5)

    def test_negative_variable(self):
        self.env.declare("x", 10)

        self.assertEqual(self.eval_expression("-x"), -10)

    def test_negative_expression(self):
        self.assertEqual(
            self.eval_expression("-(3 + 2)"), -5
        )

    def test_multiplication_with_negative(self):
        self.assertEqual(
            self.eval_expression("3 * -2"), -6
        )

    def test_subtracting_negative(self):
        self.assertEqual(
            self.eval_expression("5 - -3"), 8
        )

    # Comparison operators

    def test_equal(self):
        self.assertIs(self.eval_expression("5 == 5"), True)
        self.assertIs(self.eval_expression("5 == 3"), False)

    def test_not_equal(self):
        self.assertIs(self.eval_expression("5 != 3"), True)
        self.assertIs(self.eval_expression("5 != 5"), False)

    def test_less_than(self):
        self.assertIs(self.eval_expression("3 < 5"), True)
        self.assertIs(self.eval_expression("5 < 3"), False)

    def test_greater_than(self):
        self.assertIs(self.eval_expression("5 > 3"), True)
        self.assertIs(self.eval_expression("3 > 5"), False)

    def test_less_than_or_equal(self):
        self.assertIs(self.eval_expression("5 <= 5"), True)
        self.assertIs(self.eval_expression("6 <= 5"), False)

    def test_greater_than_or_equal(self):
        self.assertIs(self.eval_expression("5 >= 5"), True)
        self.assertIs(self.eval_expression("3 >= 5"), False)

    def test_negative_comparisons(self):
        self.assertIs(
            self.eval_expression("-5 < -3"), True
        )

        self.assertIs(
            self.eval_expression("-3 > -5"), True
        )

    # Function-call delegation

    def test_function_call_without_runtime(self):
        with self.assertRaisesRegex(
            RuntimeExecutionError,
            "Error: function execution is unavailable"
        ):
            self.eval_expression("add(5, 3)")

    def test_function_call_delegation(self):
        class MockRuntime:
            def call(self, name, args, env):
                self.received_name = name
                self.received_args = args
                self.received_env = env
                return 8

        runtime = MockRuntime()

        program = parse_source("print(add(5, 3));")
        node = program.statements[0].expression

        result = evaluate(node, self.env, runtime)

        self.assertEqual(result, 8)
        self.assertEqual(runtime.received_name, "add")
        self.assertEqual(len(runtime.received_args), 2)
        self.assertIs(runtime.received_env, self.env)
        self.assertIsInstance(
            runtime.received_args[0], IntegerLiteral
        )
        self.assertEqual(runtime.received_args[0].value, 5)
        self.assertEqual(runtime.received_args[1].value, 3)

    def test_array_type_argument_is_preserved(self):
        class MockRuntime:
            def call(self, name, args, env):
                self.received_name = name
                self.received_args = args
                return None

        runtime = MockRuntime()

        program = parse_source("array(int, 1000);")
        node = program.statements[0].expression

        evaluate(node, self.env, runtime)

        self.assertEqual(runtime.received_name, "array")
        self.assertIsInstance(
            runtime.received_args[0], Identifier
        )
        self.assertEqual(runtime.received_args[0].name, "int")
        self.assertEqual(runtime.received_args[1].value, 1000)

    # Helper method

    def eval_expression(self, source):
        program = parse_source(f"print({source});")
        expression = program.statements[0].expression

        return evaluate(expression, self.env)



if __name__ == "__main__":
    unittest.main()
