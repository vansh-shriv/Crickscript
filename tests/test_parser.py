import pytest

from crickscript import ast_nodes as ast
from crickscript.errors import ParseError
from crickscript.lexer import Lexer
from crickscript.parser import Parser


def parse(source: str) -> ast.Program:
    return Parser(Lexer(source).tokenize()).parse()


def parse_expr(source: str) -> ast.Expression:
    program = parse(f"INNINGS {{ RUN _ = {source} }}")
    stmt = program.innings.body.statements[0]
    assert isinstance(stmt, ast.VarDecl)
    return stmt.value


class TestStatementParsing:
    def test_var_decl(self) -> None:
        program = parse("INNINGS { RUN x = 5 }")
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.VarDecl)
        assert stmt.name == "x"
        assert isinstance(stmt.value, ast.Literal)
        assert stmt.value.value == 5

    def test_assign(self) -> None:
        program = parse("INNINGS { x = 6 }")
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.Assign)
        assert stmt.name == "x"

    def test_print(self) -> None:
        program = parse('INNINGS { SCOREBOARD("hi") }')
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.Print)

    def test_if_else(self) -> None:
        program = parse(
            'INNINGS { APPEAL (SIX) { SCOREBOARD(1) } NOTOUT { SCOREBOARD(2) } }'
        )
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.If)
        assert stmt.else_block is not None

    def test_over(self) -> None:
        program = parse("INNINGS { OVER (3) { SCOREBOARD(BALL) } }")
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.Over)

    def test_spell(self) -> None:
        program = parse("INNINGS { SPELL (SIX) { OUT } }")
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.Spell)

    def test_break_continue(self) -> None:
        program = parse("INNINGS { OVER (1) { OUT WIDE } }")
        stmts = program.innings.body.statements[0].body.statements
        assert isinstance(stmts[0], ast.Break)
        assert isinstance(stmts[1], ast.Continue)

    def test_func_decl(self) -> None:
        program = parse("BAT add(a, b) { DECLARE a + b } INNINGS {}")
        func = program.functions[0]
        assert isinstance(func, ast.FuncDecl)
        assert func.name == "add"
        assert func.params == ["a", "b"]

    def test_return(self) -> None:
        program = parse("BAT f() { DECLARE 1 } INNINGS {}")
        ret = program.functions[0].body.statements[0]
        assert isinstance(ret, ast.Return)
        assert isinstance(ret.value, ast.Literal)

    def test_throw(self) -> None:
        program = parse('INNINGS { WICKET "oops" }')
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.Throw)

    def test_expr_stmt(self) -> None:
        program = parse("INNINGS { 1 + 2 }")
        stmt = program.innings.body.statements[0]
        assert isinstance(stmt, ast.ExprStmt)

    def test_func_call(self) -> None:
        expr = parse_expr("foo(1, 2)")
        assert isinstance(expr, ast.FuncCall)
        assert expr.name == "foo"
        assert len(expr.args) == 2


class TestPrecedence:
    def test_multiplication_before_addition(self) -> None:
        expr = parse_expr("2 + 3 * 4")
        assert isinstance(expr, ast.BinaryOp)
        assert expr.operator == "+"
        assert isinstance(expr.left, ast.Literal)
        assert isinstance(expr.right, ast.BinaryOp)
        assert expr.right.operator == "*"

    def test_logical_precedence(self) -> None:
        expr = parse_expr("SIX || DUCK && DUCK")
        assert isinstance(expr, ast.BinaryOp)
        assert expr.operator == "||"
        assert isinstance(expr.right, ast.BinaryOp)
        assert expr.right.operator == "&&"


class TestPrograms:
    def test_parse_chase(self, chase_source: str) -> None:
        program = parse(chase_source)
        assert isinstance(program.innings, ast.InningsBlock)
        assert len(program.innings.body.statements) > 0

    def test_parse_functions(self, functions_source: str) -> None:
        program = parse(functions_source)
        assert len(program.functions) == 2

    def test_parse_error_demo(self, error_demo_source: str) -> None:
        program = parse(error_demo_source)
        assert len(program.functions) == 1


class TestMalformedSyntax:
    def test_missing_paren(self) -> None:
        with pytest.raises(ParseError) as exc_info:
            parse("INNINGS { SCOREBOARD(1 }")
        assert exc_info.value.line > 0

    def test_outside_loop(self) -> None:
        with pytest.raises(ParseError) as exc_info:
            parse("INNINGS { OUT }")
        assert "OUT" in exc_info.value.message

    def test_declare_outside_function(self) -> None:
        with pytest.raises(ParseError) as exc_info:
            parse("INNINGS { DECLARE 1 }")
        assert "DECLARE" in exc_info.value.message


@pytest.fixture
def chase_source() -> str:
    from pathlib import Path

    return Path(__file__).parent.joinpath("programs", "chase.crk").read_text()


@pytest.fixture
def functions_source() -> str:
    from pathlib import Path

    return Path(__file__).parent.joinpath("programs", "functions.crk").read_text()


@pytest.fixture
def error_demo_source() -> str:
    from pathlib import Path

    return Path(__file__).parent.joinpath("programs", "error_demo.crk").read_text()
