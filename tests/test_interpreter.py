import io
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

from crickscript.errors import CrickScriptRuntimeError
from crickscript.interpreter import Environment, Interpreter
from crickscript.lexer import Lexer
from crickscript.parser import Parser


def run_source(source: str) -> str:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        Interpreter().run(Parser(Lexer(source).tokenize()).parse())
    return buffer.getvalue()


def run_file(path: Path) -> tuple[str, str, int]:
    source = path.read_text(encoding="utf-8")
    out_buffer = io.StringIO()
    err_buffer = io.StringIO()
    exit_code = 0
    try:
        with redirect_stdout(out_buffer):
            Interpreter().run(Parser(Lexer(source).tokenize()).parse())
    except CrickScriptRuntimeError as error:
        err_buffer.write(error.format() + "\n")
        exit_code = 1
    return out_buffer.getvalue(), err_buffer.getvalue(), exit_code


class TestPrograms:
    def test_strike_rate_program(self, functions_source: str) -> None:
        output = run_source(functions_source)
        assert "Strike rate: 150" in output
        assert "5! = 120" in output

    def test_chase_program(self, chase_source: str) -> None:
        output = run_source(chase_source)
        assert "Over 1 complete. Score: 2" in output
        assert "Chased down!" in output

    def test_error_demo_program(self, error_demo_source: str) -> None:
        stdout, stderr, exit_code = run_file(
            Path(__file__).parent / "programs" / "error_demo.crk"
        )
        assert "Total (skipped ball 3): 12" in stdout
        assert "Cannot divide by zero" in stderr
        assert exit_code == 1


class TestControlFlow:
    def test_out_exits_loop(self) -> None:
        output = run_source(
            """
            INNINGS {
              OVER (10) {
                APPEAL (BALL == 3) { OUT }
                SCOREBOARD(BALL)
              }
            }
            """
        )
        assert output == "1\n2\n"

    def test_wide_skips_iteration(self) -> None:
        output = run_source(
            """
            INNINGS {
              RUN total = 0
              OVER (5) {
                APPEAL (BALL == 3) { WIDE }
                total = total + BALL
              }
              SCOREBOARD(total)
            }
            """
        )
        assert "12" in output


class TestScoping:
    def test_function_local_does_not_leak(self) -> None:
        source = """
        BAT f() {
          RUN local = 99
          DECLARE local
        }
        INNINGS {
          RUN result = f()
          SCOREBOARD(result)
        }
        """
        output = run_source(source)
        assert "99" in output

    def test_redeclare_in_same_scope_errors(self) -> None:
        with pytest.raises(CrickScriptRuntimeError):
            run_source("INNINGS { RUN x = 1 RUN x = 2 }")


class TestRecursion:
    def test_factorial(self) -> None:
        source = """
        BAT factorial(n) {
          APPEAL (n <= 1) { DECLARE 1 }
          DECLARE n * factorial(n - 1)
        }
        INNINGS { SCOREBOARD(factorial(5)) }
        """
        output = run_source(source)
        assert "120" in output


class TestLexicalScoping:
    def test_function_uses_parameters_not_caller_locals(self) -> None:
        source = """
        BAT pick(second) { DECLARE second }
        INNINGS {
          RUN second = 1
          SCOREBOARD(pick(2))
        }
        """
        output = run_source(source)
        assert "2" in output


@pytest.fixture
def chase_source() -> str:
    return Path(__file__).parent.joinpath("programs", "chase.crk").read_text()


@pytest.fixture
def functions_source() -> str:
    return Path(__file__).parent.joinpath("programs", "functions.crk").read_text()


@pytest.fixture
def error_demo_source() -> str:
    return Path(__file__).parent.joinpath("programs", "error_demo.crk").read_text()
