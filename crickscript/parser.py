from crickscript import ast_nodes as ast
from crickscript.errors import ParseError
from crickscript.tokens import Token, TokenType


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._current = 0
        self._loop_depth = 0
        self._function_depth = 0

    def parse(self) -> ast.Program:
        functions_before: list[ast.FuncDecl] = []
        while self._match(TokenType.BAT):
            functions_before.append(self._func_decl())
        innings = self._innings_block()
        functions_after: list[ast.FuncDecl] = []
        while self._match(TokenType.BAT):
            functions_after.append(self._func_decl())
        self._consume(TokenType.EOF, "end of file")
        return ast.Program(functions_before + functions_after, innings, innings.line)

    def _innings_block(self) -> ast.InningsBlock:
        line = self._peek().line
        self._consume(TokenType.INNINGS, "'INNINGS'")
        body = self._block()
        return ast.InningsBlock(body, line)

    def _block(self) -> ast.Block:
        line = self._peek().line
        self._consume(TokenType.LBRACE, "'{'")
        statements: list[ast.Statement] = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            statements.append(self._statement())
        self._consume(TokenType.RBRACE, "'}'")
        return ast.Block(statements, line)

    def _statement(self) -> ast.Statement:
        if self._match(TokenType.RUN):
            return self._var_decl()
        if self._match(TokenType.SCOREBOARD):
            return self._print_stmt()
        if self._match(TokenType.APPEAL):
            return self._if_stmt()
        if self._match(TokenType.OVER):
            return self._over_stmt()
        if self._match(TokenType.SPELL):
            return self._spell_stmt()
        if self._match(TokenType.OUT):
            return self._break_stmt()
        if self._match(TokenType.WIDE):
            return self._continue_stmt()
        if self._match(TokenType.DECLARE):
            return self._return_stmt()
        if self._match(TokenType.WICKET):
            return self._throw_stmt()
        if self._check(TokenType.IDENTIFIER) and self._peek_next().type == TokenType.ASSIGN:
            return self._assign_stmt()
        return ast.ExprStmt(self._expression(), self._previous().line)

    def _var_decl(self) -> ast.VarDecl:
        line = self._previous().line
        name = self._consume(TokenType.IDENTIFIER, "identifier").value
        self._consume(TokenType.ASSIGN, "'='")
        value = self._expression()
        return ast.VarDecl(name, value, line)

    def _assign_stmt(self) -> ast.Assign:
        name_token = self._consume(TokenType.IDENTIFIER, "identifier")
        self._consume(TokenType.ASSIGN, "'='")
        value = self._expression()
        return ast.Assign(name_token.value, value, name_token.line)

    def _print_stmt(self) -> ast.Print:
        line = self._previous().line
        self._consume(TokenType.LPAREN, "'('")
        value = self._expression()
        self._consume(TokenType.RPAREN, "')'")
        return ast.Print(value, line)

    def _if_stmt(self) -> ast.If:
        line = self._previous().line
        self._consume(TokenType.LPAREN, "'('")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "')'")
        then_block = self._block()
        else_block = None
        if self._match(TokenType.NOTOUT):
            else_block = self._block()
        return ast.If(condition, then_block, else_block, line)

    def _over_stmt(self) -> ast.Over:
        line = self._previous().line
        self._consume(TokenType.LPAREN, "'('")
        count = self._expression()
        self._consume(TokenType.RPAREN, "')'")
        self._loop_depth += 1
        try:
            body = self._block()
        finally:
            self._loop_depth -= 1
        return ast.Over(count, body, line)

    def _spell_stmt(self) -> ast.Spell:
        line = self._previous().line
        self._consume(TokenType.LPAREN, "'('")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "')'")
        self._loop_depth += 1
        try:
            body = self._block()
        finally:
            self._loop_depth -= 1
        return ast.Spell(condition, body, line)

    def _break_stmt(self) -> ast.Break:
        line = self._previous().line
        if self._loop_depth == 0:
            raise ParseError("'OUT' used outside of a loop", line)
        return ast.Break(line)

    def _continue_stmt(self) -> ast.Continue:
        line = self._previous().line
        if self._loop_depth == 0:
            raise ParseError("'WIDE' used outside of a loop", line)
        return ast.Continue(line)

    def _func_decl(self) -> ast.FuncDecl:
        line = self._previous().line
        name = self._consume(TokenType.IDENTIFIER, "identifier").value
        self._consume(TokenType.LPAREN, "'('")
        params: list[str] = []
        if not self._check(TokenType.RPAREN):
            params.append(self._consume(TokenType.IDENTIFIER, "identifier").value)
            while self._match(TokenType.COMMA):
                params.append(self._consume(TokenType.IDENTIFIER, "identifier").value)
        self._consume(TokenType.RPAREN, "')'")
        self._function_depth += 1
        try:
            body = self._block()
        finally:
            self._function_depth -= 1
        return ast.FuncDecl(name, params, body, line)

    def _return_stmt(self) -> ast.Return:
        line = self._previous().line
        if self._function_depth == 0:
            raise ParseError("'DECLARE' used outside of a function", line)
        value = None
        if not self._check(TokenType.RBRACE) and not self._is_statement_start():
            value = self._expression()
        return ast.Return(value, line)

    def _throw_stmt(self) -> ast.Throw:
        line = self._previous().line
        value = self._expression()
        return ast.Throw(value, line)

    def _expression(self) -> ast.Expression:
        return self._logic_or()

    def _logic_or(self) -> ast.Expression:
        expr = self._logic_and()
        while self._match(TokenType.OR):
            op = self._previous()
            right = self._logic_and()
            expr = ast.BinaryOp("||", expr, right, op.line)
        return expr

    def _logic_and(self) -> ast.Expression:
        expr = self._equality()
        while self._match(TokenType.AND):
            op = self._previous()
            right = self._equality()
            expr = ast.BinaryOp("&&", expr, right, op.line)
        return expr

    def _equality(self) -> ast.Expression:
        expr = self._comparison()
        while self._match(TokenType.EQ, TokenType.NE):
            op = self._previous()
            right = self._comparison()
            expr = ast.BinaryOp(op.value, expr, right, op.line)
        return expr

    def _comparison(self) -> ast.Expression:
        expr = self._term()
        while self._match(TokenType.GT, TokenType.GE, TokenType.LT, TokenType.LE):
            op = self._previous()
            right = self._term()
            expr = ast.BinaryOp(op.value, expr, right, op.line)
        return expr

    def _term(self) -> ast.Expression:
        expr = self._factor()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            op = self._previous()
            right = self._factor()
            expr = ast.BinaryOp(op.value, expr, right, op.line)
        return expr

    def _factor(self) -> ast.Expression:
        expr = self._unary()
        while self._match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self._previous()
            right = self._unary()
            expr = ast.BinaryOp(op.value, expr, right, op.line)
        return expr

    def _unary(self) -> ast.Expression:
        if self._match(TokenType.NOT, TokenType.MINUS):
            op = self._previous()
            operand = self._unary()
            return ast.UnaryOp(op.value, operand, op.line)
        return self._primary()

    def _primary(self) -> ast.Expression:
        if self._match(TokenType.INT, TokenType.FLOAT, TokenType.STRING):
            return ast.Literal(self._previous().value, self._previous().line)
        if self._match(TokenType.SIX):
            return ast.Literal(True, self._previous().line)
        if self._match(TokenType.DUCK):
            return ast.Literal(False, self._previous().line)
        if self._match(TokenType.BALL):
            return ast.BallRef(self._previous().line)
        if self._match(TokenType.IDENTIFIER):
            name = self._previous().value
            line = self._previous().line
            if self._match(TokenType.LPAREN):
                args: list[ast.Expression] = []
                if not self._check(TokenType.RPAREN):
                    args.append(self._expression())
                    while self._match(TokenType.COMMA):
                        args.append(self._expression())
                self._consume(TokenType.RPAREN, "')'")
                return ast.FuncCall(name, args, line)
            return ast.Identifier(name, line)
        if self._match(TokenType.LPAREN):
            expr = self._expression()
            self._consume(TokenType.RPAREN, "')'")
            return expr
        token = self._peek()
        raise ParseError(f"Expected expression but found '{token.value}'", token.line)

    def _is_statement_start(self) -> bool:
        return self._check(
            TokenType.RUN,
            TokenType.SCOREBOARD,
            TokenType.APPEAL,
            TokenType.OVER,
            TokenType.SPELL,
            TokenType.OUT,
            TokenType.WIDE,
            TokenType.DECLARE,
            TokenType.WICKET,
            TokenType.RBRACE,
            TokenType.EOF,
        ) or (
            self._check(TokenType.IDENTIFIER)
            and self._peek_next().type == TokenType.ASSIGN
        )

    def _match(self, *types: TokenType) -> bool:
        for token_type in types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _consume(self, token_type: TokenType, description: str) -> Token:
        if self._check(token_type):
            return self._advance()
        token = self._peek()
        raise ParseError(f"Expected {description} but found '{token.value}'", token.line)

    def _check(self, *types: TokenType) -> bool:
        return self._peek().type in types

    def _advance(self) -> Token:
        if not self._is_at_end():
            self._current += 1
        return self._previous()

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self) -> Token:
        return self._tokens[self._current]

    def _peek_next(self) -> Token:
        if self._current + 1 >= len(self._tokens):
            return self._tokens[-1]
        return self._tokens[self._current + 1]

    def _previous(self) -> Token:
        return self._tokens[self._current - 1]
