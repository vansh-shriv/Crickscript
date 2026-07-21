import pytest

from crickscript.errors import LexError
from crickscript.lexer import Lexer
from crickscript.tokens import TokenType


def token_types(source: str) -> list[TokenType]:
    return [token.type for token in Lexer(source).tokenize()]


def token_values(source: str) -> list:
    return [token.value for token in Lexer(source).tokenize()]


class TestKeywords:
    @pytest.mark.parametrize(
        "keyword",
        [
            "INNINGS",
            "RUN",
            "SCOREBOARD",
            "APPEAL",
            "NOTOUT",
            "OVER",
            "BALL",
            "SPELL",
            "OUT",
            "WIDE",
            "BAT",
            "DECLARE",
            "WICKET",
            "SIX",
            "DUCK",
        ],
    )
    def test_keywords(self, keyword: str) -> None:
        types = token_types(keyword)
        assert types[0] == TokenType[keyword]
        assert types[-1] == TokenType.EOF


class TestLiterals:
    def test_integer(self) -> None:
        tokens = Lexer("42").tokenize()
        assert tokens[0].type == TokenType.INT
        assert tokens[0].value == 42

    def test_float(self) -> None:
        tokens = Lexer("3.14").tokenize()
        assert tokens[0].type == TokenType.FLOAT
        assert tokens[0].value == 3.14

    def test_string_with_escapes(self) -> None:
        tokens = Lexer('"Howzat!\\n"').tokenize()
        assert tokens[0].type == TokenType.STRING
        assert tokens[0].value == "Howzat!\n"

    def test_identifier(self) -> None:
        tokens = Lexer("score_1").tokenize()
        assert tokens[0].type == TokenType.IDENTIFIER
        assert tokens[0].value == "score_1"


class TestOperators:
    def test_multi_char_operators(self) -> None:
        source = "== != <= >= && ||"
        types = token_types(source)
        assert types[:6] == [
            TokenType.EQ,
            TokenType.NE,
            TokenType.LE,
            TokenType.GE,
            TokenType.AND,
            TokenType.OR,
        ]

    def test_single_char_operators(self) -> None:
        source = "+ - * / % < > ! = ( ) { } ,"
        types = token_types(source)
        assert TokenType.PLUS in types
        assert TokenType.ASSIGN in types
        assert TokenType.LBRACE in types


class TestComments:
    def test_line_comment(self) -> None:
        types = token_types("// comment only\nRUN")
        assert types[0] == TokenType.RUN

    def test_sledge_comment(self) -> None:
        types = token_types("SLEDGE: sledging comment\nRUN")
        assert types[0] == TokenType.RUN


class TestLineColumn:
    def test_line_tracking(self) -> None:
        tokens = Lexer("RUN\nSCOREBOARD").tokenize()
        assert tokens[0].line == 1
        assert tokens[1].line == 2

    def test_column_tracking(self) -> None:
        tokens = Lexer("RUN x").tokenize()
        assert tokens[0].column == 1
        assert tokens[1].column == 5


class TestPrograms:
    def test_chase_program(self, chase_source: str) -> None:
        tokens = Lexer(chase_source).tokenize()
        assert tokens[0].type == TokenType.INNINGS
        assert tokens[-1].type == TokenType.EOF
        assert TokenType.OUT in [t.type for t in tokens]

    def test_functions_program(self, functions_source: str) -> None:
        tokens = Lexer(functions_source).tokenize()
        assert tokens[0].type == TokenType.BAT
        assert TokenType.INNINGS in [t.type for t in tokens]

    def test_error_demo_program(self, error_demo_source: str) -> None:
        tokens = Lexer(error_demo_source).tokenize()
        assert TokenType.WIDE in [t.type for t in tokens]
        assert TokenType.WICKET in [t.type for t in tokens]


class TestMalformedInput:
    def test_unexpected_character(self) -> None:
        with pytest.raises(LexError) as exc_info:
            Lexer("RUN x = $").tokenize()
        assert exc_info.value.line == 1
        assert "$" in exc_info.value.message

    def test_unterminated_string(self) -> None:
        with pytest.raises(LexError) as exc_info:
            Lexer('"hello').tokenize()
        assert exc_info.value.line == 1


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
