import sys

from crickscript.errors import CrickScriptError
from crickscript.interpreter import Environment, Interpreter
from crickscript.lexer import Lexer
from crickscript.parser import Parser


def _wrap_repl_source(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith("BAT "):
        return f"{stripped}\nINNINGS {{}}"
    return f"INNINGS {{ {stripped} }}"


def run_repl() -> int:
    env = Environment()
    interpreter = Interpreter(env)
    print("CrickScript REPL (Ctrl+C or Ctrl+D to exit)")
    while True:
        try:
            line = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line.strip():
            continue
        try:
            source = _wrap_repl_source(line)
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            for func in program.functions:
                interpreter._register_function(func, env)
            for stmt in program.innings.body.statements:
                result = interpreter.execute(stmt, env)
                if result is not None:
                    print(result)
        except CrickScriptError as error:
            print(error.format(), file=sys.stderr)


def main() -> None:
    sys.exit(run_repl())


if __name__ == "__main__":
    main()
