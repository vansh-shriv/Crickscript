"""Tests targeting uncovered branches for 100% coverage on core modules."""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from dataclasses import dataclass
from unittest.mock import patch

import pytest

from crickscript import ast_nodes as ast
from crickscript.errors import LexError, ParseError
from crickscript.interpreter import BreakSignal, Environment, Interpreter
from crickscript.lexer import Lexer
from crickscript.parser import Parser
from crickscript.tokens import Token, TokenType


def parse(source: str) -> ast.Program:
    return Parser(Lexer(source).tokenize()).parse()


def run_source(source: str) -> str:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        Interpreter().run(parse(source))
    return buffer.getvalue()


# --- Lexer -------------------------------------------------------------------


class TestLexerCoverage:
    def test_string_newline_without_closing_quote(self) -> None:
        with pytest.raises(LexError, match="Unterminated string"):
            Lexer('"hello\n').tokenize()

    def test_string_trailing_backslash_at_eof(self) -> None:
        with pytest.raises(LexError, match="Unterminated string"):
            Lexer('"hello\\').tokenize()

    def test_string_escape_sequences(self) -> None:
        tokens = Lexer(r'"quote: \" slash: \\ other: \q"').tokenize()
        assert tokens[0].value == 'quote: " slash: \\ other: q'

    def test_peek_next_at_end_of_source(self) -> None:
        lexer = Lexer("9")
        lexer.tokenize()
        assert lexer._peek_next() == "\0"


# --- Parser ------------------------------------------------------------------


class TestParserCoverage:
    def test_function_declared_after_innings(self) -> None:
        program = parse("INNINGS {}\nBAT late() { DECLARE 1 }")
        assert len(program.functions) == 1
        assert program.functions[0].name == "late"

    def test_wide_outside_loop(self) -> None:
        with pytest.raises(ParseError, match="WIDE"):
            parse("INNINGS { WIDE }")

    def test_invalid_expression_token(self) -> None:
        with pytest.raises(ParseError, match="Expected expression"):
            parse("INNINGS { + 1 }")

    def test_peek_next_at_end_of_tokens(self) -> None:
        parser = Parser([Token(TokenType.EOF, None, 1, 1)])
        assert parser._peek_next().type == TokenType.EOF


# --- Interpreter -------------------------------------------------------------


class TestInterpreterCoverage:
    def test_public_evaluate_and_execute(self) -> None:
        interpreter = Interpreter()
        env = Environment()
        program = parse("INNINGS { RUN x = 7 }")
        stmt = program.innings.body.statements[0]
        interpreter.execute(stmt, env)
        expr = ast.Identifier("x", 1)
        assert interpreter.evaluate(expr, env) == 7

    def test_expr_stmt_returns_value(self) -> None:
        interpreter = Interpreter()
        program = parse("INNINGS { 1 + 2 }")
        stmt = program.innings.body.statements[0]
        assert interpreter.execute(stmt, Environment()) == 3

    def test_over_outer_break_signal_handler(self) -> None:
        with patch("crickscript.interpreter.range", side_effect=BreakSignal()):
            run_source("INNINGS { OVER (1) { SCOREBOARD(1) } }")

    def test_spell_continue(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN n = 0
              SPELL (n < 3) {
                n = n + 1
                APPEAL (n == 2) { WIDE }
                SCOREBOARD(n)
              }
            }
            """
        )
        assert output == "1\n3\n"

    def test_spell_outer_break_signal_handler(self) -> None:
        interpreter = Interpreter()
        program = parse("INNINGS { SPELL (SIX) { } }")
        spell = program.innings.body.statements[0]
        env = Environment()
        calls = {"count": 0}

        original = interpreter._eval_expression

        def eval_with_break(expr, current_env):
            calls["count"] += 1
            if calls["count"] == 2:
                raise BreakSignal()
            return original(expr, current_env)

        with patch.object(interpreter, "_eval_expression", side_effect=eval_with_break):
            interpreter._exec_statement(spell, env)

    def test_logical_and_returns_right_when_left_truthy(self) -> None:
        output = run_source("INNINGS { SCOREBOARD(SIX && 42) }")
        assert "42" in output

    def test_logical_or_returns_right_when_left_falsy(self) -> None:
        output = run_source("INNINGS { SCOREBOARD(DUCK || 42) }")
        assert "42" in output

    def test_function_without_declare_returns_duck(self) -> None:
        output = run_source(
            """
            BAT noop() { RUN x = 1 }
            INNINGS { SCOREBOARD(noop()) }
            """
        )
        assert "False" in output

    def test_over_accepts_whole_float_count(self) -> None:
        output = run_source("INNINGS { OVER (2.0) { SCOREBOARD(BALL) } }")
        assert output == "1\n2\n"

    def test_falsy_zero_float(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN ran = DUCK
              APPEAL (0.0) { ran = SIX }
              SCOREBOARD(ran)
            }
            """
        )
        assert "False" in output

    def test_falsy_empty_string(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN ran = SIX
              APPEAL ("") { ran = DUCK }
              SCOREBOARD(ran)
            }
            """
        )
        assert "True" in output

    def test_apply_binary_unknown_operator(self) -> None:
        interpreter = Interpreter()
        with pytest.raises(Exception, match="Unknown operator"):
            interpreter._apply_binary("??", 1, 2, 1)

    def test_type_name_branches(self) -> None:
        interpreter = Interpreter()
        assert interpreter._type_name(True) == "boolean"
        assert interpreter._type_name(1) == "integer"
        assert interpreter._type_name(1.5) == "float"
        assert interpreter._type_name("x") == "string"
        assert interpreter._type_name([]) == "list"

    def test_unknown_statement_type(self) -> None:
        @dataclass
        class FakeStmt:
            line: int = 1

        interpreter = Interpreter()
        with pytest.raises(Exception, match="Unknown statement type"):
            interpreter._exec_statement(FakeStmt(), Environment())  # type: ignore[arg-type]

    def test_unknown_expression_type(self) -> None:
        @dataclass
        class FakeExpr:
            line: int = 1

        interpreter = Interpreter()
        with pytest.raises(Exception, match="Unknown expression type"):
            interpreter._eval_expression(FakeExpr(), Environment())  # type: ignore[arg-type]
