# CrickScript 🏏

A toy programming language where every keyword is cricket terminology. CrickScript is a small, dynamically-typed interpreter built from scratch — hand-written lexer, recursive-descent parser, AST, and tree-walking evaluator.

File extension: `.crk`

## The Pitch

You don't write `if`, `for`, `while`, `return`, `break`, or `print`. You write `APPEAL`, `OVER`, `SPELL`, `DECLARE`, `OUT`, and `SCOREBOARD`. Cricket already has a control-flow concept for almost everything a language needs.

| Cricket term | Programming concept |
|---|---|
| `RUN` | variable declaration |
| `SCOREBOARD` | print / output |
| `APPEAL` / `NOTOUT` | if / else |
| `OVER(n)` | fixed-count for loop; exposes implicit `BALL` counter (1-indexed) |
| `SPELL` | while loop |
| `OUT` | break |
| `WIDE` | continue |
| `BAT` | function definition |
| `DECLARE` | return |
| `WICKET` | throw / raise an error |
| `INNINGS` | program entry point |
| `SIX` / `DUCK` | boolean `true` / `false` |

## Quick Start

```bash
git clone <your-repo-url>
cd CrickScript
pip install -e ".[dev]"

# scaffold a new program, run it, and open the REPL
crickscript new my_game
crickscript run my_game.crk
crickscript repl
```

## Example

```crk
BAT strikeRate(runs, balls) {
  DECLARE (runs / balls) * 100
}

INNINGS {
  RUN sr = strikeRate(45, 30)
  SCOREBOARD("Strike rate: " + sr)
}
```

```bash
$ crickscript run examples/strike_rate.crk
Strike rate: 150.0
5! = 120
```

## CLI

After install, the `crickscript` command is available globally.

| Command | Description |
|---|---|
| `crickscript run <file>` | Execute a `.crk` file |
| `crickscript check <file>` | Validate syntax without running |
| `crickscript eval <snippet>` | Run a one-line snippet |
| `crickscript new <name>` | Create a starter `.crk` file |
| `crickscript repl` | Start the interactive REPL |

### Run a program

```bash
crickscript run examples/chase.crk
```

Use `-` to read from stdin:

```bash
# Windows
type examples\chase.crk | crickscript run -

# macOS / Linux
cat examples/chase.crk | crickscript run -
```

### Check syntax

```bash
crickscript check examples/error_demo.crk
# CrickScript check passed: examples/error_demo.crk
```

### Eval a snippet

Runs the snippet inside an `INNINGS` block — useful for quick experiments.

```bash
# PowerShell
crickscript eval 'SCOREBOARD(""Hello from the pavilion!"")'

# bash
crickscript eval 'SCOREBOARD("Hello from the pavilion!")'
```

### Scaffold a new file

```bash
crickscript new my_game
# Created my_game.crk

crickscript new my_game --force   # overwrite if it already exists
```

Generated files include a stub `BAT` function and an `INNINGS` block you can edit and run immediately.

### REPL

```bash
crickscript repl
```

Variables and functions persist across lines in the same session:

```
>>> RUN x = 10
>>> SCOREBOARD(x + 5)
15
>>> BAT double(n) { DECLARE n * 2 }
>>> SCOREBOARD(double(21))
42
```

## Example Programs

| File | What it demonstrates |
|---|---|
| [`examples/chase.crk`](./examples/chase.crk) | `OVER`, `APPEAL`, `OUT`, nested control flow |
| [`examples/strike_rate.crk`](./examples/strike_rate.crk) | `BAT` functions and recursion (factorial) |
| [`examples/error_demo.crk`](./examples/error_demo.crk) | `WIDE`, `WICKET`, runtime errors |

## Errors

All errors use cricket commentary style:

```
NOBALL! Expected ')' but found '{' at line 7.
WICKET! Undefined variable 'x' at line 12.
```

Lex and parse errors print to **stderr** and exit with a non-zero code.

## Project Structure

```
crickscript/
├── crickscript/       # interpreter package
│   ├── lexer.py       # tokenizer
│   ├── parser.py      # recursive-descent parser
│   ├── interpreter.py # tree-walking evaluator
│   ├── cli.py         # command-line interface
│   └── repl.py        # interactive REPL
├── examples/          # sample .crk programs
├── tests/             # pytest suite (108 tests)
├── LANGUAGE_SPEC.md   # grammar and semantics
├── IMPLEMENTATION_SPEC.md
└── ROADMAP.md
```

## Testing

```bash
pytest
pytest --cov=crickscript.lexer --cov=crickscript.parser --cov=crickscript.interpreter
```

Core modules (`lexer`, `parser`, `interpreter`) have 100% test coverage.

## Project Docs

- [`LANGUAGE_SPEC.md`](./LANGUAGE_SPEC.md) — full grammar, token reference, and semantics
- [`IMPLEMENTATION_SPEC.md`](./IMPLEMENTATION_SPEC.md) — build spec for the interpreter
- [`ROADMAP.md`](./ROADMAP.md) — weekend build plan

## Why This Project

Most student portfolios look identical: a RAG chatbot, a resume screener, a Kaggle notebook. An interpreter is different — it shows you understand how code actually runs under the hood: tokenization, parsing, operator precedence, scoping, and call stacks. CrickScript is small enough to finish in a weekend, memorable enough to talk about in interviews.

## Status

✅ **Complete** — lexer, parser, interpreter, CLI (`run`, `check`, `eval`, `new`, `repl`), REPL, example programs, and full test suite.
