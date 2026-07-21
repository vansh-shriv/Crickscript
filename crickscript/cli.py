import argparse
import sys
from pathlib import Path

from crickscript.errors import CrickScriptError
from crickscript.interpreter import Interpreter
from crickscript.lexer import Lexer
from crickscript.parser import Parser
from crickscript.repl import run_repl
from crickscript.tokens import KEYWORDS


def _read_source(path_arg: str) -> str:
    if path_arg == "-":
        return sys.stdin.read()
    return Path(path_arg).read_text(encoding="utf-8")


def _execute_source(source: str) -> None:
    tokens = Lexer(source).tokenize()
    program = Parser(tokens).parse()
    Interpreter().run(program)


def run_file(path_arg: str) -> int:
    try:
        source = _read_source(path_arg)
        _execute_source(source)
        return 0
    except CrickScriptError as error:
        print(error.format(), file=sys.stderr)
        return 1


def check_file(path_arg: str) -> int:
    try:
        source = _read_source(path_arg)
        Lexer(source).tokenize()
        Parser(Lexer(source).tokenize()).parse()
        target = "stdin" if path_arg == "-" else path_arg
        print(f"CrickScript check passed: {target}")
        return 0
    except CrickScriptError as error:
        print(error.format(), file=sys.stderr)
        return 1


def eval_snippet(source: str) -> int:
    wrapped = f"INNINGS {{ {source} }}"
    try:
        _execute_source(wrapped)
        return 0
    except CrickScriptError as error:
        print(error.format(), file=sys.stderr)
        return 1


def _is_valid_identifier(name: str) -> bool:
    if not name:
        return False
    if not (name[0].isalpha() or name[0] == "_"):
        return False
    if not all(ch.isalnum() or ch == "_" for ch in name[1:]):
        return False
    return name not in KEYWORDS


def _scaffold_source(func_name: str) -> str:
    return (
        f"BAT {func_name}() {{\n"
        f"  // TODO: implement {func_name}()\n"
        f"  DECLARE\n"
        f"}}\n\n"
        "INNINGS {\n"
        f"  SCOREBOARD({func_name}())\n"
        "}\n"
    )


def new_file(path_arg: str, *, force: bool = False) -> int:
    """
    Create a starter `.crk` file users can immediately run.
    """
    target = Path(path_arg)
    if target.suffix.lower() != ".crk":
        target = target.with_suffix(".crk")

    if target.exists() and not force:
        print(f"Error: file '{target}' already exists. Use --force to overwrite.", file=sys.stderr)
        return 1

    func_name = target.stem
    if not _is_valid_identifier(func_name):
        func_name = "main"

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_scaffold_source(func_name), encoding="utf-8")
        print(f"Created {target}")
        return 0
    except OSError as e:
        print(f"Error: could not create '{target}': {e}", file=sys.stderr)
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="crickscript",
        description="CrickScript — a cricket-themed toy programming language",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run a CrickScript file")
    run_parser.add_argument("path", help="Path to a .crk file, or '-' for stdin")

    check_parser = subparsers.add_parser(
        "check", help="Validate a CrickScript file without running it"
    )
    check_parser.add_argument(
        "path", help="Path to a .crk file to validate, or '-' for stdin"
    )

    eval_parser = subparsers.add_parser(
        "eval", help="Execute a one-line CrickScript snippet"
    )
    eval_parser.add_argument(
        "source",
        nargs="+",
        help="Snippet to run inside an INNINGS block",
    )

    subparsers.add_parser("repl", help="Start the interactive REPL")

    new_parser = subparsers.add_parser(
        "new", help="Create a starter .crk file to get started quickly"
    )
    new_parser.add_argument(
        "path",
        help="New file path (use .crk extension or omit it)",
    )
    new_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing file",
    )

    args = parser.parse_args()
    if args.command == "run":
        sys.exit(run_file(args.path))
    if args.command == "check":
        sys.exit(check_file(args.path))
    if args.command == "eval":
        sys.exit(eval_snippet(" ".join(args.source)))
    if args.command == "repl":
        sys.exit(run_repl())
    if args.command == "new":
        sys.exit(new_file(args.path, force=bool(args.force)))


if __name__ == "__main__":
    main()
