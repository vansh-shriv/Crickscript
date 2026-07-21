# CrickScript — Weekend Roadmap

A realistic day-by-day plan to go from zero to a working, tested interpreter in one weekend. Times are rough guides, not hard blocks — the point is the ordering: each phase should fully work before you move to the next, so you never end the weekend with something half-broken end-to-end.

## Day 1 (Saturday)

**Hour 1 — Setup**
- Read `LANGUAGE_SPEC.md` once fully before writing code.
- Set up the repo: `pyproject.toml`, virtualenv, `pytest` installed, the file structure from `IMPLEMENTATION_SPEC.md` §3 scaffolded (empty files are fine).
- Write the three example `.crk` programs from `LANGUAGE_SPEC.md` §7 into `examples/` — you'll use these as fixtures for every later test.

**Hours 2–4 — Lexer (Phase 1)**
- Implement `tokens.py` and `lexer.py`.
- Write `test_lexer.py` alongside it, not after — tokenize each example program and assert the token stream is correct before moving on.
- Don't skip the malformed-input tests; they're cheap now and painful to retrofit later.

**Hours 5–7 — Parser (Phase 2)**
- Implement `ast_nodes.py` and `parser.py`.
- This is the hardest single stretch of the weekend — budget the most focus time here, especially the expression precedence chain (`_logic_or` down to `_primary`).
- Write `test_parser.py` in parallel; the precedence test (`2 + 3 * 4`) is worth writing first since it'll catch structural bugs early.

**Hour 8 — Checkpoint**
- By end of Day 1 you should be able to parse all three example programs into a correct AST (even though nothing executes yet). If the parser isn't solid, it's worth staying here rather than rushing into Day 2's interpreter work on a shaky foundation.

## Day 2 (Sunday)

**Hours 1–3 — Interpreter core (Phase 3, part 1)**
- Implement `Environment` and the core of `Interpreter`: variable declaration/assignment, arithmetic/comparison/logical expressions, `SCOREBOARD`, `APPEAL`/`NOTOUT`.
- Get `strike_rate.crk`-style straight-line programs (no loops yet) running end to end first.

**Hours 4–5 — Control flow (Phase 3, part 2)**
- Add `OVER`, `SPELL`, `OUT`, `WIDE` via the `BreakSignal`/`ContinueSignal` exception pattern from `IMPLEMENTATION_SPEC.md` §4.5.
- Run `chase.crk` end to end.

**Hours 6–7 — Functions (Phase 3, part 3)**
- Add `BAT`/`DECLARE`, function calls, and lexical scoping via `ReturnSignal`.
- Add the recursion test (factorial) — this is a good moment to double check functions close over their *definition* environment, not the caller's.
- Add `WICKET` and confirm `error_demo.crk` produces the expected error output.

**Hour 8 — CLI + REPL (Phase 4)**
- Implement `cli.py` and `repl.py`.
- Confirm `crickscript run examples/chase.crk` works from an actual terminal, not just via pytest.

**Hour 9 — Polish (Phase 5)**
- Finalize `README.md`, run `pytest --cov` and fill any coverage gaps on the core three modules.
- Push to GitHub with a clean commit history (or at least a good final commit message — this repo's commit log is itself part of the portfolio).
- Optional: record a 30–60 second terminal GIF of the REPL in action for the README and a LinkedIn post.

## If You Finish Early (Stretch)

Pick at most one — resist scope creep on a project whose value is in being *finished*, not maximal:
- `CAUGHT` block for exception handling around `WICKET`
- A minimal VS Code TextMate grammar so `.crk` files get syntax highlighting
- A `SQUAD` array type with indexing

## A Note on Using an AI Coding Agent

If you hand `IMPLEMENTATION_SPEC.md` to an AI coding agent to accelerate the boilerplate, get the most value by doing the lexer and parser's core logic yourself first (even a rough draft) and using the agent for tests, the CLI/REPL wiring, and polish. The lexer/parser/interpreter design decisions are exactly what you'll be asked to explain in an interview — the parts worth having actually written yourself, not just reviewed.
