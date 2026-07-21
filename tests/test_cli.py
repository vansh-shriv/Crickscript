import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from crickscript import cli


def test_run_file_success() -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        exit_code = cli.run_file("examples/strike_rate.crk")
    assert exit_code == 0
    assert "Strike rate: 150.0" in stdout.getvalue()
    assert stderr.getvalue() == ""


def test_run_file_failure() -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        exit_code = cli.run_file("examples/error_demo.crk")
    assert exit_code == 1
    assert "WICKET!" in stderr.getvalue()


def test_check_file_success() -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        exit_code = cli.check_file("examples/chase.crk")
    assert exit_code == 0
    assert "check passed" in stdout.getvalue()
    assert stderr.getvalue() == ""


def test_check_file_failure(tmp_path: Path) -> None:
    bad_file = tmp_path / "bad.crk"
    bad_file.write_text("INNINGS { RUN x = }", encoding="utf-8")

    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        exit_code = cli.check_file(str(bad_file))
    assert exit_code == 1
    assert "NOBALL!" in stderr.getvalue()


def test_eval_snippet_success() -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        exit_code = cli.eval_snippet('SCOREBOARD("Runs: " + 42)')
    assert exit_code == 0
    assert "Runs: 42" in stdout.getvalue()
    assert stderr.getvalue() == ""


def test_main_eval_joins_multiple_shell_args(monkeypatch) -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr(
        "sys.argv",
        ["crickscript", "eval", 'SCOREBOARD("Runs:', '"', "+", "42)"],
    )
    with redirect_stdout(stdout), redirect_stderr(stderr):
        try:
            cli.main()
        except SystemExit as exc:
            assert exc.code == 0
    assert "Runs: 42" in stdout.getvalue()


def test_new_creates_file(tmp_path: Path) -> None:
    out = io.StringIO()
    err = io.StringIO()
    target = tmp_path / "starter.crk"
    with redirect_stdout(out), redirect_stderr(err):
        exit_code = cli.new_file(str(target))
    assert exit_code == 0
    assert err.getvalue() == ""
    assert target.exists()
    assert "BAT" in target.read_text(encoding="utf-8")
    assert "INNINGS" in target.read_text(encoding="utf-8")


def test_new_refuses_to_overwrite_without_force(tmp_path: Path) -> None:
    target = tmp_path / "starter.crk"
    target.write_text("INNINGS { }", encoding="utf-8")

    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        exit_code = cli.new_file(str(target), force=False)
    assert exit_code == 1
    assert "already exists" in err.getvalue()


def test_new_overwrites_with_force(tmp_path: Path) -> None:
    target = tmp_path / "starter.crk"
    target.write_text("INNINGS { }", encoding="utf-8")

    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        exit_code = cli.new_file(str(target), force=True)
    assert exit_code == 0
    assert err.getvalue() == ""
    assert "SCOREBOARD" in target.read_text(encoding="utf-8")
