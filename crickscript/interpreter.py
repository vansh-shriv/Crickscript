from __future__ import annotations

from typing import Any

from crickscript import ast_nodes as ast
from crickscript.errors import CrickScriptRuntimeError


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


class Environment:
    def __init__(self, parent: Environment | None = None) -> None:
        self._values: dict[str, Any] = {}
        self.parent = parent

    def define(self, name: str, value: Any) -> None:
        self._values[name] = value

    def get(self, name: str) -> Any:
        if name in self._values:
            return self._values[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise KeyError(name)

    def assign(self, name: str, value: Any) -> None:
        if name in self._values:
            self._values[name] = value
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise KeyError(name)

    def has_local(self, name: str) -> bool:
        return name in self._values


class Interpreter:
    def __init__(self, env: Environment | None = None) -> None:
        self._globals = env or Environment()
        self._functions: dict[str, ast.FuncDecl] = {}
        self._function_envs: dict[str, Environment] = {}

    def run(self, program: ast.Program) -> None:
        for func in program.functions:
            self._register_function(func, self._globals)
        self._exec_block(program.innings.body, self._globals)

    def evaluate(self, node: ast.Expression, env: Environment) -> Any:
        return self._eval_expression(node, env)

    def execute(self, node: ast.Statement, env: Environment) -> Any:
        return self._exec_statement(node, env)

    def _register_function(self, func: ast.FuncDecl, env: Environment) -> None:
        self._functions[func.name] = func
        self._function_envs[func.name] = env

    def _exec_block(self, block: ast.Block, env: Environment) -> None:
        local_env = Environment(env)
        for stmt in block.statements:
            self._exec_statement(stmt, local_env)

    def _exec_statement(self, stmt: ast.Statement, env: Environment) -> Any:
        if isinstance(stmt, ast.VarDecl):
            if env.has_local(stmt.name):
                raise CrickScriptRuntimeError(
                    f"Variable '{stmt.name}' already declared", stmt.line
                )
            env.define(stmt.name, self._eval_expression(stmt.value, env))
            return None
        if isinstance(stmt, ast.Assign):
            value = self._eval_expression(stmt.value, env)
            try:
                env.assign(stmt.name, value)
            except KeyError:
                raise CrickScriptRuntimeError(
                    f"Undefined variable '{stmt.name}'", stmt.line
                ) from None
            return None
        if isinstance(stmt, ast.Print):
            print(self._eval_expression(stmt.value, env))
            return None
        if isinstance(stmt, ast.If):
            if self._is_truthy(self._eval_expression(stmt.condition, env)):
                self._exec_block(stmt.then_block, env)
            elif stmt.else_block is not None:
                self._exec_block(stmt.else_block, env)
            return None
        if isinstance(stmt, ast.Over):
            count_value = self._eval_expression(stmt.count, env)
            count = self._as_non_negative_int(count_value, stmt.line)
            try:
                for ball in range(1, count + 1):
                    loop_env = Environment(env)
                    loop_env.define("BALL", ball)
                    try:
                        self._exec_block(stmt.body, loop_env)
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
            except BreakSignal:
                pass
            return None
        if isinstance(stmt, ast.Spell):
            try:
                while self._is_truthy(self._eval_expression(stmt.condition, env)):
                    try:
                        self._exec_block(stmt.body, env)
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
            except BreakSignal:
                pass
            return None
        if isinstance(stmt, ast.Break):
            raise BreakSignal()
        if isinstance(stmt, ast.Continue):
            raise ContinueSignal()
        if isinstance(stmt, ast.Return):
            value = (
                self._eval_expression(stmt.value, env)
                if stmt.value is not None
                else False
            )
            raise ReturnSignal(value)
        if isinstance(stmt, ast.Throw):
            value = self._eval_expression(stmt.value, env)
            raise CrickScriptRuntimeError(str(value), stmt.line)
        if isinstance(stmt, ast.ExprStmt):
            return self._eval_expression(stmt.expression, env)
        raise CrickScriptRuntimeError(
            f"Unknown statement type: {type(stmt).__name__}", stmt.line
        )

    def _eval_expression(self, expr: ast.Expression, env: Environment) -> Any:
        if isinstance(expr, ast.Literal):
            return expr.value
        if isinstance(expr, ast.Identifier):
            try:
                return env.get(expr.name)
            except KeyError:
                raise CrickScriptRuntimeError(
                    f"Undefined variable '{expr.name}'", expr.line
                ) from None
        if isinstance(expr, ast.BallRef):
            try:
                return env.get("BALL")
            except KeyError:
                raise CrickScriptRuntimeError(
                    "'BALL' used outside of an OVER loop", expr.line
                ) from None
        if isinstance(expr, ast.UnaryOp):
            operand = self._eval_expression(expr.operand, env)
            if expr.operator == "!":
                return not self._is_truthy(operand)
            if expr.operator == "-":
                return -self._as_number(operand, expr.line)
        if isinstance(expr, ast.BinaryOp):
            if expr.operator == "&&":
                left = self._eval_expression(expr.left, env)
                if not self._is_truthy(left):
                    return left
                return self._eval_expression(expr.right, env)
            if expr.operator == "||":
                left = self._eval_expression(expr.left, env)
                if self._is_truthy(left):
                    return left
                return self._eval_expression(expr.right, env)
            left = self._eval_expression(expr.left, env)
            right = self._eval_expression(expr.right, env)
            return self._apply_binary(expr.operator, left, right, expr.line)
        if isinstance(expr, ast.FuncCall):
            return self._call_function(expr, env)
        raise CrickScriptRuntimeError(
            f"Unknown expression type: {type(expr).__name__}", expr.line
        )

    def _call_function(self, call: ast.FuncCall, env: Environment) -> Any:
        if call.name not in self._functions:
            raise CrickScriptRuntimeError(
                f"Undefined function '{call.name}'", call.line
            )
        func = self._functions[call.name]
        if len(call.args) != len(func.params):
            raise CrickScriptRuntimeError(
                f"Function '{call.name}' expects {len(func.params)} arguments "
                f"but got {len(call.args)}",
                call.line,
            )
        closure_env = self._function_envs[call.name]
        call_env = Environment(closure_env)
        for param, arg_expr in zip(func.params, call.args):
            call_env.define(param, self._eval_expression(arg_expr, env))
        try:
            self._exec_block(func.body, call_env)
        except ReturnSignal as signal:
            return signal.value
        return False

    def _apply_binary(
        self, operator: str, left: Any, right: Any, line: int
    ) -> Any:
        if operator == "+":
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            return self._as_number(left, line) + self._as_number(right, line)
        if operator == "-":
            return self._as_number(left, line) - self._as_number(right, line)
        if operator == "*":
            return self._as_number(left, line) * self._as_number(right, line)
        if operator == "/":
            return self._as_number(left, line) / self._as_number(right, line)
        if operator == "%":
            return self._as_number(left, line) % self._as_number(right, line)
        if operator in ("==", "!="):
            result = left == right
            return result if operator == "==" else not result
        if operator in ("<", ">", "<=", ">="):
            left_num = self._as_number(left, line)
            right_num = self._as_number(right, line)
            if operator == "<":
                return left_num < right_num
            if operator == ">":
                return left_num > right_num
            if operator == "<=":
                return left_num <= right_num
            return left_num >= right_num
        raise CrickScriptRuntimeError(f"Unknown operator '{operator}'", line)

    def _is_truthy(self, value: Any) -> bool:
        if value is False:
            return False
        if value == 0 or value == 0.0:
            return False
        if value == "":
            return False
        return True

    def _as_number(self, value: Any, line: int) -> int | float:
        if isinstance(value, (int, float)):
            return value
        raise CrickScriptRuntimeError(
            f"Expected number but got {self._type_name(value)}", line
        )

    def _as_non_negative_int(self, value: Any, line: int) -> int:
        number = self._as_number(value, line)
        if isinstance(number, float) and number.is_integer():
            number = int(number)
        if not isinstance(number, int) or number < 0:
            raise CrickScriptRuntimeError(
                "OVER count must be a non-negative integer", line
            )
        return number

    def _type_name(self, value: Any) -> str:
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, int):
            return "integer"
        if isinstance(value, float):
            return "float"
        if isinstance(value, str):
            return "string"
        return type(value).__name__
