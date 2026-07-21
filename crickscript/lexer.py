from crickscript.errors import LexError
from crickscript.tokens import KEYWORDS, Token, TokenType

class Lexer:
    def __init__(self, source: str) -> None:
        self._source = source
        self._pos = 0
        self._line = 1
        self._column = 1

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while not self._is_at_end():
            self._skip_whitespace_and_comments()
            if self._is_at_end():
                break
            tokens.append(self._next_token())
        tokens.append(Token(TokenType.EOF, None, self._line, self._column))
        return tokens

    def _next_token(self) -> Token:
        start_line = self._line
        start_column = self._column
        ch = self._advance()

        if ch.isalpha() or ch == "_":
            return self._identifier(start_line, start_column, ch)
        if ch.isdigit():
            return self._number(start_line, start_column, ch)
        if ch == '"':
            return self._string(start_line, start_column)

        two_char = ch + self._peek()
        if two_char == "==":
            self._advance()
            return Token(TokenType.EQ, "==", start_line, start_column)
        if two_char == "!=":
            self._advance()
            return Token(TokenType.NE, "!=", start_line, start_column)
        if two_char == "<=":
            self._advance()
            return Token(TokenType.LE, "<=", start_line, start_column)
        if two_char == ">=":
            self._advance()
            return Token(TokenType.GE, ">=", start_line, start_column)
        if two_char == "&&":
            self._advance()
            return Token(TokenType.AND, "&&", start_line, start_column)
        if two_char == "||":
            self._advance()
            return Token(TokenType.OR, "||", start_line, start_column)

        single_char_map = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "%": TokenType.PERCENT,
            "<": TokenType.LT,
            ">": TokenType.GT,
            "!": TokenType.NOT,
            "=": TokenType.ASSIGN,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            "{": TokenType.LBRACE,
            "}": TokenType.RBRACE,
            ",": TokenType.COMMA,
        }
        if ch in single_char_map:
            return Token(single_char_map[ch], ch, start_line, start_column)

        raise LexError(f"Unexpected character '{ch}'", start_line)

    def _identifier(self, line: int, column: int, first: str) -> Token:
        value = first
        while self._peek().isalnum() or self._peek() == "_":
            value += self._advance()
        token_type = KEYWORDS.get(value, TokenType.IDENTIFIER)
        return Token(token_type, value, line, column)

    def _number(self, line: int, column: int, first: str) -> Token:
        value = first
        is_float = False
        while self._peek().isdigit():
            value += self._advance()
        if self._peek() == "." and self._peek_next().isdigit():
            is_float = True
            value += self._advance()
            while self._peek().isdigit():
                value += self._advance()
        if is_float:
            return Token(TokenType.FLOAT, float(value), line, column)
        return Token(TokenType.INT, int(value), line, column)

    def _string(self, line: int, column: int) -> Token:
        value = ""
        while not self._is_at_end() and self._peek() != '"':
            if self._peek() == "\n":
                raise LexError("Unterminated string literal", line)
            if self._peek() == "\\":
                self._advance()
                if self._is_at_end():
                    raise LexError("Unterminated string literal", line)
                esc = self._advance()
                if esc == "n":
                    value += "\n"
                elif esc == '"':
                    value += '"'
                elif esc == "\\":
                    value += "\\"
                else:
                    value += esc
            else:
                value += self._advance()
        if self._is_at_end():
            raise LexError("Unterminated string literal", line)
        self._advance()
        return Token(TokenType.STRING, value, line, column)

    def _skip_whitespace_and_comments(self) -> None:
        while not self._is_at_end():
            ch = self._peek()
            if ch in " \t\r":
                self._advance()
            elif ch == "\n":
                self._advance()
                self._line += 1
                self._column = 1
            elif ch == "/" and self._peek_next() == "/":
                while not self._is_at_end() and self._peek() != "\n":
                    self._advance()
            elif ch == "S" and self._source[self._pos : self._pos + 7] == "SLEDGE:":
                while not self._is_at_end() and self._peek() != "\n":
                    self._advance()
            else:
                break

    def _is_at_end(self) -> bool:
        return self._pos >= len(self._source)

    def _peek(self) -> str:
        if self._is_at_end():
            return "\0"
        return self._source[self._pos]

    def _peek_next(self) -> str:
        if self._pos + 1 >= len(self._source):
            return "\0"
        return self._source[self._pos + 1]

    def _advance(self) -> str:
        ch = self._source[self._pos]
        self._pos += 1
        self._column += 1
        return ch
