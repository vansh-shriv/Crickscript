import io
from contextlib import redirect_stdout

import pytest

from crickscript.errors import CrickScriptRuntimeError
from crickscript.interpreter import Interpreter
from crickscript.lexer import Lexer
from crickscript.parser import Parser


def run_source(source: str) -> str:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        Interpreter().run(Parser(Lexer(source).tokenize()).parse())
    return buffer.getvalue()


class TestExpressions:
    def test_unary_not(self) -> None:
        output = run_source('INNINGS { SCOREBOARD(!DUCK) }')
        assert "True" in output

    def test_unary_minus(self) -> None:
        output = run_source("INNINGS { SCOREBOARD(-5) }")
        assert "-5" in output

    def test_modulo(self) -> None:
        output = run_source("INNINGS { SCOREBOARD(10 % 3) }")
        assert "1" in output

    def test_comparison_operators(self) -> None:
        output = run_source(
            """
            INNINGS {
              SCOREBOARD(1 < 2)
              SCOREBOARD(2 > 1)
              SCOREBOARD(2 <= 2)
              SCOREBOARD(3 >= 3)
              SCOREBOARD(1 != 2)
            }
            """
        )
        assert output.count("True") == 5

    def test_logical_short_circuit(self) -> None:
        output = run_source(
            """
            INNINGS {
              SCOREBOARD(DUCK && SIX)
              SCOREBOARD(SIX || DUCK)
            }
            """
        )
        assert "False" in output
        assert "True" in output


class TestSpellLoop:
    def test_spell_runs_while_truthy(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN n = 3
              SPELL (n > 0) {
                SCOREBOARD(n)
                n = n - 1
              }
            }
            """
        )
        assert "3\n2\n1\n" == output

    def test_spell_break(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN n = 5
              SPELL (SIX) {
                APPEAL (n == 3) { OUT }
                SCOREBOARD(n)
                n = n - 1
              }
            }
            """
        )
        assert output == "5\n4\n"


class TestErrors:
    def test_undefined_variable(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="Undefined variable"):
            run_source("INNINGS { SCOREBOARD(missing) }")

    def test_assign_undefined_variable(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="Undefined variable"):
            run_source("INNINGS { missing = 1 }")

    def test_undefined_function(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="Undefined function"):
            run_source("INNINGS { SCOREBOARD(nope()) }")

    def test_wrong_argument_count(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="expects 1 arguments"):
            run_source(
                """
                BAT one(x) { DECLARE x }
                INNINGS { SCOREBOARD(one(1, 2)) }
                """
            )

    def test_ball_outside_over(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="BALL"):
            run_source("INNINGS { SCOREBOARD(BALL) }")

    def test_non_numeric_comparison(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="Expected number"):
            run_source('INNINGS { SCOREBOARD("a" < "b") }')

    def test_non_numeric_arithmetic(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="Expected number"):
            run_source('INNINGS { SCOREBOARD("a" - "b") }')

    def test_invalid_over_count(self) -> None:
        with pytest.raises(CrickScriptRuntimeError, match="non-negative integer"):
            run_source("INNINGS { OVER (-1) { } }")


class TestFunctions:
    def test_bare_declare_returns_duck(self) -> None:
        output = run_source(
            """
            BAT empty() { DECLARE }
            INNINGS { SCOREBOARD(empty()) }
            """
        )
        assert "False" in output

    def test_string_concat_with_number(self) -> None:
        output = run_source('INNINGS { SCOREBOARD("runs: " + 42) }')
        assert "runs: 42" in output
