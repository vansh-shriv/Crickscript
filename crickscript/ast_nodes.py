from dataclasses import dataclass
from typing import Any

@dataclass
class Program:
    functions: list["FuncDecl"]
    innings: "InningsBlock"
    line: int = 0


@dataclass
class InningsBlock:
    body: "Block"
    line: int


@dataclass
class Block:
    statements: list["Statement"]
    line: int


@dataclass
class VarDecl:
    name: str
    value: "Expression"
    line: int


@dataclass
class Assign:
    name: str
    value: "Expression"
    line: int


@dataclass
class Print:
    value: "Expression"
    line: int


@dataclass
class If:
    condition: "Expression"
    then_block: Block
    else_block: Block | None
    line: int


@dataclass
class Over:
    count: "Expression"
    body: Block
    line: int


@dataclass
class Spell:
    condition: "Expression"
    body: Block
    line: int


@dataclass
class Break:
    line: int


@dataclass
class Continue:
    line: int


@dataclass
class FuncDecl:
    name: str
    params: list[str]
    body: Block
    line: int


@dataclass
class Return:
    value: "Expression | None"
    line: int


@dataclass
class Throw:
    value: "Expression"
    line: int


@dataclass
class ExprStmt:
    expression: "Expression"
    line: int


@dataclass
class BinaryOp:
    operator: str
    left: "Expression"
    right: "Expression"
    line: int


@dataclass
class UnaryOp:
    operator: str
    operand: "Expression"
    line: int


@dataclass
class Literal:
    value: Any
    line: int


@dataclass
class Identifier:
    name: str
    line: int


@dataclass
class BallRef:
    line: int


@dataclass
class FuncCall:
    name: str
    args: list["Expression"]
    line: int


Statement = (
    VarDecl
    | Assign
    | Print
    | If
    | Over
    | Spell
    | Break
    | Continue
    | FuncDecl
    | Return
    | Throw
    | ExprStmt
)

Expression = (
    BinaryOp
    | UnaryOp
    | Literal
    | Identifier
    | BallRef
    | FuncCall
)
