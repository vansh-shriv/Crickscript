from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    # Keywords
    INNINGS = auto()
    RUN = auto()
    SCOREBOARD = auto()
    APPEAL = auto()
    NOTOUT = auto()
    OVER = auto()
    BALL = auto()
    SPELL = auto()
    OUT = auto()
    WIDE = auto()
    BAT = auto()
    DECLARE = auto()
    WICKET = auto()
    SIX = auto()
    DUCK = auto()

    # Literals
    INT = auto()
    FLOAT = auto()
    STRING = auto()
    IDENTIFIER = auto()

    # Operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    EQ = auto()
    NE = auto()
    LT = auto()
    GT = auto()
    LE = auto()
    GE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    ASSIGN = auto()

    # Punctuation
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    COMMA = auto()

    EOF = auto()


KEYWORDS: dict[str, TokenType] = {
    "INNINGS": TokenType.INNINGS,
    "RUN": TokenType.RUN,
    "SCOREBOARD": TokenType.SCOREBOARD,
    "APPEAL": TokenType.APPEAL,
    "NOTOUT": TokenType.NOTOUT,
    "OVER": TokenType.OVER,
    "BALL": TokenType.BALL,
    "SPELL": TokenType.SPELL,
    "OUT": TokenType.OUT,
    "WIDE": TokenType.WIDE,
    "BAT": TokenType.BAT,
    "DECLARE": TokenType.DECLARE,
    "WICKET": TokenType.WICKET,
    "SIX": TokenType.SIX,
    "DUCK": TokenType.DUCK,
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: Any
    line: int
    column: int
